// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package io.ololabs.examples.prometheus;

import com.fasterxml.jackson.core.StreamReadFeature;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.json.JsonMapper;
import io.ololabs.toolgate.sdk.annotations.AuthType;
import io.ololabs.toolgate.sdk.annotations.Destination;
import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.ErrorDecl;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Global;
import io.ololabs.toolgate.sdk.annotations.HttpAuth;
import io.ololabs.toolgate.sdk.annotations.HttpMethod;
import io.ololabs.toolgate.sdk.annotations.HttpRoute;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.Secret;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.annotations.ValueType;
import io.ololabs.toolgate.sdk.context.RouteCall;
import io.ololabs.toolgate.sdk.context.ToolContext;
import io.ololabs.toolgate.sdk.errors.ToolBusinessError;
import io.ololabs.toolgate.sdk.errors.ToolConfigurationError;
import io.ololabs.toolgate.sdk.errors.ToolInputError;
import io.ololabs.toolgate.sdk.errors.UpstreamError;
import java.io.IOException;
import java.math.BigDecimal;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Duration;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.format.DateTimeParseException;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.Base64;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;
import java.util.regex.Pattern;

@ToolPackage(id = "examples.prometheus", name = "Prometheus diagnostics", publisher = "ToolGate Examples",
        description = "Read approved metric queries and active alerts from a configured Prometheus API.")
@Destination(id = "prometheus-api", hostSetting = "PrometheusApiHost")
@Global(name = "NamedQueries", type = ValueType.OBJECT,
        description = "Map of exact approved names to fixed PromQL expressions.")
@Global(name = "AllowedAlertNames", type = ValueType.STRING, maxLength = 8192,
        description = "Comma-separated exact alert names; empty denies access.")
@Global(name = "MaxSeries", type = ValueType.INT, defaultValue = "100", min = "1", max = "100",
        description = "Maximum series per query, also used to calculate the range sample budget.")
@Secret(name = "PrometheusAuthorization")
@HttpAuth(id = "prometheus-auth", type = AuthType.API_KEY, header = "Authorization", secret = "PrometheusAuthorization")
@HttpRoute(id = "query.instant", destination = "prometheus-api", method = HttpMethod.GET, auth = "prometheus-auth",
        path = "/api/v1/query", query = {"query", "time", "timeout"},
        maxRequestBytes = 32768, maxResponseBytes = 262144, timeoutMs = 10000)
@HttpRoute(id = "query.range", destination = "prometheus-api", method = HttpMethod.GET, auth = "prometheus-auth",
        path = "/api/v1/query_range", query = {"query", "start", "end", "step", "timeout"},
        maxRequestBytes = 32768, maxResponseBytes = 262144, timeoutMs = 10000)
@HttpRoute(id = "alerts.list", destination = "prometheus-api", method = HttpMethod.GET, auth = "prometheus-auth",
        path = "/api/v1/alerts", maxRequestBytes = 32768, maxResponseBytes = 262144, timeoutMs = 10000)
public class PrometheusTools {
    private static final int MAX_SAMPLES = 10000;
    private static final Duration MAX_WINDOW = Duration.ofHours(24);
    private static final Instant MIN_TIME = Instant.parse("0000-01-01T00:00:00Z");
    private static final Instant MAX_TIME = Instant.parse("9999-12-31T23:59:59.999999999Z");
    private static final String TIMEOUT = "8s";
    private static final Pattern NAME = Pattern.compile("[A-Za-z0-9_.:-]{1,128}");
    private static final Pattern SAMPLE = Pattern.compile(
            "(?:NaN|[+-]Inf|[+-]?(?:[0-9]+(?:\\.[0-9]*)?|\\.[0-9]+)(?:[eE][+-]?[0-9]+)?)");
    private static final Pattern AUTH = Pattern.compile("(?i)\\b(Basic|Bearer)[ \\t]+([A-Za-z0-9._~+/=-]+)");
    private static final ObjectMapper JSON = JsonMapper.builder()
            .enable(StreamReadFeature.STRICT_DUPLICATE_DETECTION)
            .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS)
            .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
            .disable(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES).build();

    public record Sample(BigDecimal timestamp, String value) {}
    public record InstantItem(Map<String, String> labels, BigDecimal timestamp, String value) {}
    public record RangeItem(Map<String, String> labels, List<Sample> samples) {}
    public record Alert(String name, String state,
            @Param(description = "When the alert became active, if provided", required = false) String activeAt,
            Map<String, String> labels,
            @Param(description = "Summary annotation, if provided", required = false) String summary) {}
    public record InstantResult(List<InstantItem> items, List<String> warnings, boolean truncated,
            @Param(description = "Continuation for the same query and evaluation time", required = false) String cursor) {}
    public record RangeResult(List<RangeItem> items, List<String> warnings, boolean truncated,
            @Param(description = "Continuation for the same query and range", required = false) String cursor) {}
    public record AlertsResult(List<Alert> items, boolean truncated,
            @Param(description = "Continuation for the same alert allowlist", required = false) String cursor) {}

    // Prometheus samples are heterogeneous JSON arrays (number, string). Keep the nodes until validated.
    private record Envelope(JsonNode status, JsonNode data, JsonNode warnings, JsonNode errorType, JsonNode error) {}
    private record QueryData(JsonNode resultType, List<JsonNode> result) {}
    private record SeriesInfo(JsonNode metric, JsonNode value, JsonNode values, JsonNode histogram, JsonNode histograms) {}
    private record AlertData(List<JsonNode> alerts) {}
    private record AlertInfo(JsonNode labels, JsonNode annotations, JsonNode state, JsonNode activeAt) {}
    private record Cursor(int offset, Instant at, byte[] scope, byte[] snapshot) {}
    private record Page<T>(List<T> items, boolean truncated, String cursor) {}

    @ServerTool(name = "metrics.instant", title = "Read an approved instant metric query",
            description = "Evaluate a named, administrator-defined PromQL expression at one instant. Returns vector samples.",
            effect = EffectSafety.READ_ONLY, routes = "query.instant", errors = {
                @ErrorDecl(code = "RESOURCE_NOT_ALLOWED", description = "Query name is not approved."),
                @ErrorDecl(code = "NOT_FOUND", description = "Prometheus endpoint not found."),
                @ErrorDecl(code = "INVALID_RESPONSE", description = "Malformed or unsupported Prometheus response."),
                @ErrorDecl(code = "PROMETHEUS_ERROR", description = "Prometheus reported a query error."),
                @ErrorDecl(code = "RESULT_LIMIT", description = "Response exceeds the configured result budget.")
            })
    @Example(arguments = "{\"queryName\":\"orders-error-rate\",\"at\":\"2026-10-13T10:00:00Z\"}", exchanges = "exchanges/instant.json")
    @Example(arguments = "{\"queryName\":\"not-approved\"}", expectedError = "RESOURCE_NOT_ALLOWED")
    public InstantResult instant(
            @Param(description = "Approved query name", minLength = 1, maxLength = 128) String queryName,
            @Param(description = "ISO 8601 evaluation time; defaults to the current instant", required = false,
                    maxLength = 40, format = "date-time") String at,
            @Param(description = "Series per page", defaultValue = "20", min = "1", max = "50") int limit,
            @Param(description = "Continuation from this query", required = false, maxLength = 128) String cursor,
            ToolContext context) {
        String expression = expression(context, queryName);
        int ceiling = ceiling(context);
        Cursor previous = decode(cursor);
        Instant evaluation = at == null ? (previous == null ? Instant.now() : previous.at()) : time(at);
        byte[] scope = scope("instant", queryName, expression, evaluation.toString(), Integer.toString(ceiling));
        checkScope(previous, scope, evaluation);
        Envelope envelope = read(context.http().route("query.instant").query("query", expression)
                .query("time", evaluation.toString()).query("timeout", TIMEOUT));
        QueryData data = queryData(envelope, "vector", ceiling);
        List<InstantItem> items = new ArrayList<>();
        for (JsonNode node : data.result()) {
            SeriesInfo series = floatSeries(node);
            Sample point = sample(series.value());
            items.add(new InstantItem(labels(series.metric()), point.timestamp(), point.value()));
        }
        Page<InstantItem> page = page(items, limit, previous, scope, evaluation);
        return new InstantResult(page.items(), warnings(envelope), page.truncated(), page.cursor());
    }

    @ServerTool(name = "metrics.range", title = "Read an approved range metric query",
            description = "Evaluate a named PromQL expression over a bounded range. Series and sample budgets apply before requests.",
            effect = EffectSafety.READ_ONLY, routes = "query.range", errors = {
                @ErrorDecl(code = "RESOURCE_NOT_ALLOWED", description = "Query name is not approved."),
                @ErrorDecl(code = "NOT_FOUND", description = "Prometheus endpoint not found."),
                @ErrorDecl(code = "INVALID_RESPONSE", description = "Malformed or unsupported Prometheus response."),
                @ErrorDecl(code = "PROMETHEUS_ERROR", description = "Prometheus reported a query error."),
                @ErrorDecl(code = "RESULT_LIMIT", description = "Response exceeds the configured result budget.")
            })
    @Example(arguments = "{\"queryName\":\"orders-error-rate\",\"start\":\"2026-10-13T10:00:00Z\",\"end\":\"2026-10-13T10:01:00Z\"}", exchanges = "exchanges/range.json")
    @Example(arguments = "{\"queryName\":\"orders-error-rate\",\"start\":\"2026-10-13T00:00:00Z\",\"end\":\"2026-10-15T00:00:00Z\"}", expectedError = "INVALID_ARGUMENT")
    public RangeResult range(
            @Param(description = "Approved query name", minLength = 1, maxLength = 128) String queryName,
            @Param(description = "ISO 8601 inclusive start", maxLength = 40, format = "date-time") String start,
            @Param(description = "ISO 8601 inclusive end", maxLength = 40, format = "date-time") String end,
            @Param(description = "Step in seconds", defaultValue = "60", min = "1", max = "86400") int stepSeconds,
            @Param(description = "Series per page", defaultValue = "20", min = "1", max = "50") int limit,
            @Param(description = "Continuation from this query and range", required = false, maxLength = 128) String cursor,
            ToolContext context) {
        String expression = expression(context, queryName);
        int ceiling = ceiling(context);
        Instant from = time(start), to = time(end);
        // Preserve the caller's ordering and maximum-window constraints before rounding.
        if (to.isBefore(from) || to.isAfter(from.plus(MAX_WINDOW)))
            throw new ToolInputError("Expected an ordered range of at most 24 hours.");
        // Prometheus evaluates ranges at millisecond precision. Use the effective timestamps
        // consistently for the point budget, request, cursor scope and response bounds.
        from = from.truncatedTo(ChronoUnit.MILLIS);
        to = to.truncatedTo(ChronoUnit.MILLIS);
        Duration window = Duration.between(from, to);
        long points = window.getSeconds() / stepSeconds + 1;
        if (points > MAX_SAMPLES / ceiling)
            throw new ToolInputError("Range and step exceed the configured sample budget.");
        Cursor previous = decode(cursor);
        byte[] scope = scope("range", queryName, expression, from.toString(), to.toString(),
                Integer.toString(stepSeconds), Integer.toString(ceiling));
        checkScope(previous, scope, Instant.EPOCH);
        Envelope envelope = read(context.http().route("query.range").query("query", expression)
                .query("start", from.toString()).query("end", to.toString()).query("step", stepSeconds)
                .query("timeout", TIMEOUT));
        QueryData data = queryData(envelope, "matrix", ceiling);
        List<RangeItem> items = new ArrayList<>();
        int total = 0;
        for (JsonNode node : data.result()) {
            SeriesInfo series = floatSeries(node);
            if (series.values() == null || !series.values().isArray()) throw malformed();
            int count = series.values().size();
            if (count > points || total + count > MAX_SAMPLES) throw resultLimit();
            total += count;
            List<Sample> samples = new ArrayList<>();
            BigDecimal last = null;
            for (JsonNode value : series.values()) {
                Sample point = sample(value);
                if (point.timestamp().compareTo(epoch(from)) < 0 || point.timestamp().compareTo(epoch(to)) > 0
                        || (last != null && point.timestamp().compareTo(last) <= 0)) throw malformed();
                samples.add(point);
                last = point.timestamp();
            }
            items.add(new RangeItem(labels(series.metric()), List.copyOf(samples)));
        }
        Page<RangeItem> page = page(items, limit, previous, scope, Instant.EPOCH);
        return new RangeResult(page.items(), warnings(envelope), page.truncated(), page.cursor());
    }

    @ServerTool(name = "alerts.list", title = "List approved active Prometheus alerts",
            description = "Read active alerts filtered by the administrator's exact alert-name allowlist.",
            effect = EffectSafety.READ_ONLY, routes = "alerts.list", errors = {
                @ErrorDecl(code = "RESOURCE_NOT_ALLOWED", description = "No alert names are approved."),
                @ErrorDecl(code = "NOT_FOUND", description = "Prometheus endpoint not found."),
                @ErrorDecl(code = "INVALID_RESPONSE", description = "Malformed Prometheus response."),
                @ErrorDecl(code = "PROMETHEUS_ERROR", description = "Prometheus reported an error.")
            })
    @Example(arguments = "{}", exchanges = "exchanges/alerts.json")
    @Example(arguments = "{\"limit\":51}", expectedError = "INVALID_ARGUMENT")
    public AlertsResult alerts(
            @Param(description = "Alerts per page", defaultValue = "20", min = "1", max = "50") int limit,
            @Param(description = "Continuation from alerts.list", required = false, maxLength = 128) String cursor,
            ToolContext context) {
        Set<String> allowed = new TreeSet<>();
        for (String entry : context.global().getStringValue("AllowedAlertNames").split(",")) {
            String name = entry.trim();
            if (!name.isEmpty()) {
                if (!NAME.matcher(name).matches()) throw new ToolConfigurationError("Invalid alert name in allowlist.");
                allowed.add(name);
            }
        }
        if (allowed.isEmpty()) throw denied();
        Cursor previous = decode(cursor);
        byte[] scope = scope("alerts", String.join(",", allowed));
        checkScope(previous, scope, Instant.EPOCH);
        Envelope envelope = read(context.http().route("alerts.list"));
        AlertData data = convert(envelope.data(), AlertData.class);
        if (data.alerts() == null) throw malformed();
        List<Alert> items = new ArrayList<>();
        for (JsonNode node : data.alerts()) {
            AlertInfo alert = convert(node, AlertInfo.class);
            if (alert.labels() == null || !alert.labels().isObject()) throw malformed();
            String name = string(alert.labels().get("alertname"), 128);
            if (!allowed.contains(name)) continue;
            String state = string(alert.state(), 32);
            if (!Set.of("pending", "firing").contains(state)) throw malformed();
            String activeAt = optional(alert.activeAt(), 40);
            if (activeAt != null) {
                try { OffsetDateTime.parse(activeAt); } catch (DateTimeParseException e) { throw malformed(); }
            }
            String summary = null;
            if (alert.annotations() != null && !alert.annotations().isNull()) {
                if (!alert.annotations().isObject()) throw malformed();
                summary = optional(alert.annotations().get("summary"), 2048);
            }
            items.add(new Alert(name, state, activeAt, labels(alert.labels()), summary));
        }
        // Provider alert iteration order is unspecified. Curated labels are sorted maps;
        // the JSON key covers every returned field (including optional ones).
        items.sort(Comparator.comparing(alert -> JSON.valueToTree(alert).toString()));
        Page<Alert> page = page(items, limit, previous, scope, Instant.EPOCH);
        return new AlertsResult(page.items(), page.truncated(), page.cursor());
    }

    private static String expression(ToolContext context, String name) {
        if (!NAME.matcher(name).matches()) throw new ToolInputError("Expected a plain query name.");
        Map<?, ?> queries = context.global().getObjectValue("NamedQueries", Map.class);
        if (queries == null || queries.isEmpty() || !queries.containsKey(name)) throw denied();
        if (queries.size() > 100) throw new ToolConfigurationError("Too many named queries.");
        Object value = queries.get(name);
        // Worst-case percent encoding stays within the 32 KiB request limit.
        if (!(value instanceof String expr) || expr.isBlank() || expr.getBytes(StandardCharsets.UTF_8).length > 8192)
            throw new ToolConfigurationError("Invalid configured PromQL expression.");
        return expr;
    }

    private static int ceiling(ToolContext context) {
        int n = context.global().getIntValue("MaxSeries");
        if (n < 1 || n > 100) throw new ToolConfigurationError("Invalid configured series ceiling.");
        return n;
    }

    private static Instant time(String value) {
        try {
            Instant at = OffsetDateTime.parse(value).toInstant();
            if (at.isBefore(MIN_TIME) || at.isAfter(MAX_TIME)) throw new ToolInputError("Date-time is out of range.");
            return at;
        } catch (DateTimeParseException e) { throw new ToolInputError("Expected an ISO 8601 date-time with offset."); }
    }

    private static BigDecimal epoch(Instant at) {
        return BigDecimal.valueOf(at.getEpochSecond()).add(BigDecimal.valueOf(at.getNano(), 9));
    }

    private static Envelope read(RouteCall call) {
        byte[] body;
        try { body = call.send(byte[].class); }
        catch (UpstreamError e) {
            if (e.status().orElse(0) == 404) throw new ToolBusinessError("NOT_FOUND", "Prometheus endpoint not found.");
            throw e;
        }
        Envelope envelope;
        try { envelope = JSON.readValue(body, Envelope.class); }
        catch (IOException | IllegalArgumentException e) { throw malformed(); }
        if (envelope == null) throw malformed();
        String status = string(envelope.status(), 16);
        if ("error".equals(status)) {
            String kind = optional(envelope.errorType(), 64);
            String detail = optional(envelope.error(), 2048);
            Map<String, Object> info = new TreeMap<>();
            if (kind != null) info.put("errorType", kind);
            if (detail != null) info.put("error", detail);
            List<String> providerWarnings = warnings(envelope);
            if (!providerWarnings.isEmpty()) info.put("warnings", providerWarnings);
            throw new ToolBusinessError("PROMETHEUS_ERROR", "Prometheus reported an error.", info);
        }
        if (!"success".equals(status) || envelope.data() == null || !envelope.data().isObject()) throw malformed();
        return envelope;
    }

    private static QueryData queryData(Envelope envelope, String expectedType, int ceiling) {
        QueryData data = convert(envelope.data(), QueryData.class);
        if (!expectedType.equals(string(data.resultType(), 16)) || data.result() == null) throw malformed();
        if (data.result().size() > ceiling) throw resultLimit();
        return data;
    }

    private static <T> T convert(JsonNode node, Class<T> type) {
        if (node == null || !node.isObject()) throw malformed();
        try { return JSON.treeToValue(node, type); }
        catch (IOException | IllegalArgumentException e) { throw malformed(); }
    }

    private static SeriesInfo floatSeries(JsonNode node) {
        SeriesInfo series = convert(node, SeriesInfo.class);
        if ((series.histogram() != null && !series.histogram().isNull())
                || (series.histograms() != null && !series.histograms().isNull()
                    && (!series.histograms().isArray() || !series.histograms().isEmpty()))) throw malformed();
        return series;
    }

    private static Sample sample(JsonNode node) {
        if (node == null || !node.isArray() || node.size() != 2 || !node.get(0).isNumber()
                || !node.get(1).isTextual()) throw malformed();
        BigDecimal timestamp = node.get(0).decimalValue();
        if (timestamp.precision() > 24 || Math.abs((long) timestamp.scale()) > 9
                || timestamp.abs().compareTo(BigDecimal.valueOf(Instant.MAX.getEpochSecond())) > 0) throw malformed();
        String value = node.get(1).textValue();
        if (value.length() > 128 || !SAMPLE.matcher(value).matches()) throw malformed();
        return new Sample(timestamp, value);
    }

    private static Map<String, String> labels(JsonNode node) {
        if (node == null || !node.isObject() || node.size() > 100) throw malformed();
        Map<String, String> labels = new TreeMap<>();
        node.properties().forEach(entry -> {
            String key = entry.getKey();
            if (key.isBlank() || key.length() > 256 || !maskAuthorization(key).equals(key)) throw malformed();
            labels.put(key, string(entry.getValue(), 2048));
        });
        return Collections.unmodifiableMap(labels);
    }

    private static List<String> warnings(Envelope envelope) {
        JsonNode node = envelope.warnings();
        if (node == null || node.isNull()) return List.of();
        if (!node.isArray() || node.size() > 32) throw malformed();
        List<String> warnings = new ArrayList<>();
        node.forEach(w -> warnings.add(string(w, 2048)));
        return List.copyOf(warnings);
    }

    private static String string(JsonNode node, int max) {
        if (node == null || !node.isTextual() || node.textValue().length() > max) throw malformed();
        return maskAuthorization(node.textValue());
    }

    private static String maskAuthorization(String text) {
        return AUTH.matcher(text).replaceAll(match -> {
            if ("Bearer".equalsIgnoreCase(match.group(1))) return "[REDACTED]";
            try {
                for (byte b : Base64.getDecoder().decode(match.group(2))) {
                    if (b == ':') return "[REDACTED]";
                }
            } catch (IllegalArgumentException ignored) {
                // Ordinary text after "Basic" need not be an authorization credential.
            }
            return java.util.regex.Matcher.quoteReplacement(match.group());
        });
    }

    private static String optional(JsonNode node, int max) {
        return node == null || node.isNull() ? null : string(node, max);
    }

    private static byte[] digest(byte[] bytes) {
        try { return MessageDigest.getInstance("SHA-256").digest(bytes); }
        catch (NoSuchAlgorithmException e) { throw new IllegalStateException(e); }
    }

    private static byte[] scope(String... fields) {
        return fingerprint(List.of(fields));
    }

    private static byte[] fingerprint(Object value) {
        try { return digest(JSON.writeValueAsBytes(value)); }
        catch (IOException e) { throw new IllegalStateException("Could not fingerprint the result."); }
    }

    // Continuations identify a position, never grant access. A changed snapshot fails closed.
    private static Cursor decode(String cursor) {
        if (cursor == null) return null;
        try {
            byte[] bytes = Base64.getUrlDecoder().decode(cursor);
            if (bytes.length != 80 || !Base64.getUrlEncoder().withoutPadding().encodeToString(bytes).equals(cursor))
                throw badCursor();
            ByteBuffer b = ByteBuffer.wrap(bytes);
            int offset = b.getInt();
            long seconds = b.getLong();
            int nanos = b.getInt();
            if (offset < 1 || offset > 262144 || nanos < 0 || nanos >= 1000000000) throw badCursor();
            byte[] scope = new byte[32], snapshot = new byte[32];
            b.get(scope).get(snapshot);
            Instant at = Instant.ofEpochSecond(seconds, nanos);
            if (at.isBefore(MIN_TIME) || at.isAfter(MAX_TIME)) throw badCursor();
            return new Cursor(offset, at, scope, snapshot);
        } catch (IllegalArgumentException | java.time.DateTimeException e) {
            throw badCursor();
        }
    }

    private static void checkScope(Cursor cursor, byte[] scope, Instant at) {
        if (cursor != null && (!cursor.at().equals(at) || !MessageDigest.isEqual(cursor.scope(), scope)))
            throw badCursor();
    }

    private static <T> Page<T> page(List<T> items, int limit, Cursor cursor, byte[] scope, Instant at) {
        byte[] snapshot = fingerprint(items);
        int start = cursor == null ? 0 : cursor.offset();
        if (cursor != null && (start >= items.size() || !MessageDigest.isEqual(cursor.snapshot(), snapshot)))
            throw badCursor();
        int end = Math.min(start + limit, items.size());
        boolean more = end < items.size();
        String next = more ? Base64.getUrlEncoder().withoutPadding().encodeToString(ByteBuffer.allocate(80)
                .putInt(end).putLong(at.getEpochSecond()).putInt(at.getNano()).put(scope).put(snapshot).array()) : null;
        return new Page<>(List.copyOf(items.subList(start, end)), more, next);
    }

    private static ToolInputError badCursor() {
        return new ToolInputError("Invalid or stale continuation. Start again without a cursor.");
    }

    private static ToolBusinessError denied() {
        return new ToolBusinessError("RESOURCE_NOT_ALLOWED", "Resource is not approved.");
    }

    private static ToolBusinessError malformed() {
        return new ToolBusinessError("INVALID_RESPONSE", "Unexpected Prometheus response.");
    }

    private static ToolBusinessError resultLimit() {
        return new ToolBusinessError("RESULT_LIMIT", "Prometheus returned more series or samples than permitted.");
    }
}
