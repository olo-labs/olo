{{/* Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 */}}
{{- define "olo-device.name" -}}{{ printf "%s-olo-device" .Release.Name | trunc 45 | trimSuffix "-" }}{{- end -}}
{{- define "olo-device.labels" -}}
app.kubernetes.io/name: olo-device
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end -}}
{{- define "olo-device.image" -}}
{{- if .image.digest -}}{{ printf "%s/%s@%s" .root.Values.global.imageRegistry .image.repository .image.digest }}
{{- else -}}{{ printf "%s/%s:%s" .root.Values.global.imageRegistry .image.repository (.image.tag | default .root.Chart.AppVersion) }}{{- end -}}
{{- end -}}
