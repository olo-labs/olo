// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.tsv_to_csv;

import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolInputError;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

@ToolPackage(id = "examples.community.tsv-to-csv", name = "TSV to CSV", publisher = "laozhej")
public class TsvToCsvTools {
    public record Result(String text) {}

    @ServerTool(name = "tsv_to_csv", title = "TSV to CSV",
            description = "Convert quoted tab-separated cells into CSV with LF row endings.", effect = EffectSafety.READ_ONLY)
    @Example(arguments = "{\"text\":\"name\\tcity\\nAda\\tLeeds\"}", expectedOutput = "{\"text\":\"name,city\\nAda,Leeds\\n\"}")
    @Example(arguments = "{\"text\":\"a\\t\\\"x,y\\\"\"}", expectedOutput = "{\"text\":\"a,\\\"x,y\\\"\\n\"}")
    public Result tsvToCsv(@Param(description = "Input text") String text) {
        if (text.getBytes(StandardCharsets.UTF_8).length > 65536) {
            throw new ToolInputError("Text must fit in 64 KiB of UTF-8.");
        }
        StringBuilder csv = new StringBuilder();
        var row = new ArrayList<String>();
        StringBuilder field = new StringBuilder();
        boolean quoted = false;
        boolean closedQuote = false;
        int rows = 0;
        for (int i = 0; i < text.length(); i++) {
            char c = text.charAt(i);
            if (quoted) {
                if (c != '"') {
                    field.append(c);
                } else if (i + 1 < text.length() && text.charAt(i + 1) == '"') {
                    field.append('"');
                    i++;
                } else {
                    quoted = false;
                    closedQuote = true;
                }
            } else if (c == '\t' || c == '\n' || c == '\r') {
                finishCell(row, field);
                closedQuote = false;
                if (c != '\t') {
                    if (c == '\r' && i + 1 < text.length() && text.charAt(i + 1) == '\n') i++;
                    writeRow(csv, row, ++rows);
                }
            } else if (closedQuote || (c == '"' && field.length() != 0)) {
                throw new ToolInputError("Unexpected character in quoted TSV.");
            } else if (c == '"') {
                quoted = true;
            } else {
                field.append(c);
            }
        }
        if (quoted) throw new ToolInputError("Unclosed quoted field.");
        if (!text.isEmpty() && (closedQuote || field.length() > 0 || !row.isEmpty())) {
            finishCell(row, field);
            writeRow(csv, row, ++rows);
        }
        return new Result(csv.toString());
    }

    private static void finishCell(List<String> row, StringBuilder field) {
        if (row.size() == 1000) throw new ToolInputError("Supply at most 1000 cells per row.");
        row.add(field.toString());
        field.setLength(0);
    }

    private static void writeRow(StringBuilder csv, List<String> row, int count) {
        if (count > 1000) throw new ToolInputError("Supply at most 1000 rows.");
        for (int i = 0; i < row.size(); i++) {
            if (i != 0) csv.append(',');
            String value = row.get(i);
            boolean quote = value.chars().anyMatch(c -> c == ',' || c == '"' || c == '\r' || c == '\n');
            if (quote) csv.append('"').append(value.replace("\"", "\"\"")).append('"');
            else csv.append(value);
        }
        csv.append('\n');
        row.clear();
    }
}
