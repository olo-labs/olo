{{/* Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 */}}
{{- define "olo.name" -}}{{ printf "%s-olo" .Release.Name | trunc 45 | trimSuffix "-" }}{{- end -}}
{{- define "olo.labels" -}}
app.kubernetes.io/name: olo
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end -}}
{{- define "olo.image" -}}
{{- if .image.digest -}}{{ printf "%s/%s@%s" .root.Values.global.imageRegistry .image.repository .image.digest }}
{{- else -}}{{ printf "%s/%s:%s" .root.Values.global.imageRegistry .image.repository (.image.tag | default .root.Chart.AppVersion) }}{{- end -}}
{{- end -}}
