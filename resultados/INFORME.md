# Corpus de la tesis: parser y protocolo 2

Fecha: 2026-12-05T04:50:49Z

El parser es el de la tesis. E separa recurso, acción y propiedades, y asigna los pares en bloque. S léxico es Jaccard y TF-IDF. S MiniLM puntúa esos mismos pares y no abre otros. No hay etiquetas, no hay F1 y no hay kappa. Los niveles (Alta 0,80, Media 0,60, Baja 0,40; por debajo, Nula) siguen siendo convención.

Firmados: 64 de 70 archivos. La firma pide operaciones, schemas en `components` y propiedades directas iguales a lo esperado, y cero `$ref` de propiedad sin schema. No aplana `allOf`.

## Firma

| Archivo | OpenAPI | Ops | Schemas | Firmado |
|---|---|---|---|---|
| `reino-unido/account-info-openapi.yaml` | 3.0.0 | 29/29 | 243/243 | sí |
| `reino-unido/confirmation-funds-openapi.yaml` | 3.0.0 | 4/4 | 15/15 | sí |
| `reino-unido/event-notifications-openapi.yaml` | 3.0.0 | 1/1 | 5/5 | sí |
| `reino-unido/events-openapi.yaml` | 3.0.0 | 5/5 | 12/12 | sí |
| `reino-unido/payment-initiation-openapi.yaml` | 3.0.0 | 41/41 | 110/110 | sí |
| `reino-unido/vrp-openapi.yaml` | 3.0.0 | 9/9 | 83/83 | sí |
| `berlin-group-xs2a/core/psd2-api_v1.3.16-2025-11-27.openapi.yaml` | 3.0.1 | 45/45 | 396/396 | sí |
| `berlin-group-xs2a/extendida/psd2-api-ais-single-cards_v1.3.0_2021-06-30.openapi.yaml` | 3.0.1 | 4/4 | 72/72 | sí |
| `berlin-group-xs2a/extendida/psd2-api-confirmation-of-funds-consent_v2.0_2019-06-07.openapi.yaml` | 3.0.1 | 4/4 | 68/68 | sí |
| `berlin-group-xs2a/extendida/psd2-api-securitiesAIS_v1.0.0_2024-10-31.openapi.yaml` | 3.0.1 | 7/7 | 89/89 | sí |
| `berlin-group-xs2a/extendida/psd2-api-trusted_beneficiaries_v1.0.0_2020-05-19v1.openapi.yaml` | 3.0.1 | 1/1 | 47/47 | sí |
| `berlin-group-openfinance/core/BG_oFA_AIS_v2.4.1_20260713.openapi.yaml` | 3.0.1 | 9/9 | 135/135 | sí |
| `berlin-group-openfinance/core/BG_oFA_BASK_v2.4_20260713.openapi.yaml` | 3.0.1 | 8/8 | 153/153 | sí |
| `berlin-group-openfinance/core/BG_oFA_Consent_v2.1_20260713.openapi.yaml` | 3.0.1 | 14/14 | 165/165 | sí |
| `berlin-group-openfinance/core/BG_oFA_PIIS_v2.4.1_20260713.openapi.yaml` | 3.0.1 | 1/1 | 60/60 | sí |
| `berlin-group-openfinance/core/BG_oFA_PIS_v2.4.1_20260713.openapi.yaml` | 3.0.1 | 12/12 | 217/217 | sí |
| `berlin-group-openfinance/core/BG_oFA_PUSH_v2.4_20260713.openapi.yaml` | 3.0.1 | 1/1 | 17/17 | sí |
| `berlin-group-openfinance/diccionario/BG_oFA_dataDictionary_v2.4.0_20260713.openapi.yaml` | 3.0.1 | 0/0 | 383/383 | no (Sin operaciones: no entra al score.) |
| `berlin-group-openfinance/extendida/BG_oFA_Admin_v1.1_20260713.openapi.yaml` | 3.0.1 | 5/5 | 44/44 | sí |
| `berlin-group-openfinance/extendida/BG_oFA_DigitalCheques_v1.0.0_20261201.openapi.yaml` | 3.0.1 | 7/7 | 85/85 | sí |
| `berlin-group-openfinance/extendida/BG_oFA_Discovery_v1.2_20260713.openapi.yaml` | 3.0.1 | 6/6 | 114/114 | sí |
| `berlin-group-openfinance/extendida/BG_oFA_Document_v1.0_20260713.openapi.yaml` | 3.0.1 | 4/4 | 100/100 | sí |
| `berlin-group-openfinance/extendida/BG_oFA_Mandates_v2.0_20260713.openapi.yaml` | 3.0.1 | 8/8 | 163/163 | sí |
| `berlin-group-openfinance/extendida/BG_oFA_PushAIS_Notification_v2.3_20260713.openapi.yaml` | 3.0.1 | 4/4 | 160/160 | sí |
| `berlin-group-openfinance/extendida/BG_oFA_PushAIS_Subscription_v2.3_20260713.openapi.yaml` | 3.0.1 | 13/13 | 171/171 | sí |
| `berlin-group-openfinance/extendida/BG_oFA_RTP_v2.2_20260522.openapi.yaml` | 3.0.1 | 8/8 | 109/109 | sí |
| `berlin-group-openfinance/extendida/BG_oFA_VOP_v1.1_20260713.openapi.yaml` | 3.0.1 | 5/5 | 95/95 | sí |
| `berlin-group-openfinance/extendida/BG_oFA_XAIS_v2.2_20260713.openapi.yaml` | 3.0.1 | 21/21 | 235/235 | sí |
| `berlin-group-openfinance/extendida/BG_oFA_XPIS_v2.2_20260713.openapi.yaml` | 3.0.1 | 21/21 | 200/200 | sí |
| `francia-stet/StetPsd2Api_1.6.3.2.final_OAS2.yaml` | 2.0 | 15/15 | 0/0 | no (Swagger 2: los modelos están en definitions y el parser no los lee.) |
| `francia-stet/stetpsd2api-1.6.3.2.final-oas3.json` | 3.0.1 | 15/15 | 122/122 | sí |
| `polonia-polishapi/PolishAPI-CallBack-ver3_0.yaml` | 2.0 | 11/11 | 0/0 | no (Swagger 2: los modelos están en definitions y el parser no los lee.) |
| `polonia-polishapi/PolishAPI-ver3_0.yaml` | 2.0 | 27/27 | 0/0 | no (Swagger 2: los modelos están en definitions y el parser no los lee.) |
| `polonia-polishapi/Zmiany_PolishAPI-ver3_0_1.yaml` | 2.0 | 27/27 | 0/0 | no (Swagger 2: los modelos están en definitions y el parser no los lee.) |
| `chequia-cobs/COBS_RuleBook_AISP_PISP_V09.0.0.0.yaml` | 3.0.1 | 50/50 | 0/0 | sí |
| `australia-cdr/cds_banking.json` | 3.0.3 | 19/19 | 87/87 | sí |
| `nueva-zelanda/cuentas/account-info-nz-openapi.yaml` | 3.0.3 | 26/26 | 22/22 | sí |
| `nueva-zelanda/pagos/payment-initiation-nz-openapi.yaml` | 3.0.3 | 8/8 | 21/21 | sí |
| `barein/cuentas-transacciones.yaml` | 3.0.0 | 28/28 | 205/205 | sí |
| `barein/eventos-aspsp.yaml` | 3.0.0 | 5/5 | 16/16 | sí |
| `barein/eventos-tpp.yaml` | 3.0.0 | 1/1 | 7/7 | sí |
| `barein/pagos-parte-ii.yaml` | 3.0.0 | 16/16 | 89/89 | sí |
| `barein/pagos.yaml` | 3.0.0 | 28/28 | 109/109 | sí |
| `barein/productos.yaml` | 3.0.0 | 1/1 | 40/40 | sí |
| `emiratos-nebras/v2.1/uae-account-information-openapi.yaml` | 3.0.0 | 15/15 | 247/247 | sí |
| `emiratos-nebras/v2.1/uae-account-opening-service-initiation-openapi.yaml` | 3.0.0 | 3/3 | 66/66 | sí |
| `emiratos-nebras/v2.1/uae-atm-openapi.yaml` | 3.0.0 | 1/1 | 18/18 | sí |
| `emiratos-nebras/v2.1/uae-authorization-endpoints-openapi.yaml` | 3.0.0 | 2/2 | 127/127 | sí |
| `emiratos-nebras/v2.1/uae-bank-initiation-openapi.yaml` | 3.0.0 | 12/12 | 148/148 | sí |
| `emiratos-nebras/v2.1/uae-confirmation-of-payee-openapi.yaml` | 3.0.0 | 2/2 | 32/32 | sí |
| `emiratos-nebras/v2.1/uae-fx-service-initiation-openapi.yaml` | 3.0.0 | 4/4 | 83/83 | sí |
| `emiratos-nebras/v2.1/uae-insurance-openapi.yaml` | 3.0.0 | 52/52 | 253/253 | sí |
| `emiratos-nebras/v2.1/uae-product-openapi.yaml` | 3.0.0 | 2/2 | 82/82 | sí |
| `emiratos-nebras/v2.1/uae-webhook-template-openapi.yaml` | 3.0.0 | 1/1 | 128/128 | sí |
| `emiratos-nebras/v2.1-errata1/uae-fx-service-initiation-openapi.yaml` | 3.0.0 | 4/4 | 83/83 | sí |
| `emiratos-nebras/v2.1-errata1/uae-insurance-openapi.yaml` | 3.0.0 | 52/52 | 276/276 | sí |
| `emiratos-nebras/v2.1-errata2/uae-account-information-openapi.yaml` | 3.0.0 | 15/15 | 247/247 | sí |
| `emiratos-nebras/v2.1-errata2/uae-authorization-endpoints-openapi.yaml` | 3.0.0 | 2/2 | 130/130 | sí |
| `emiratos-nebras/v2.1-errata2/uae-bank-initiation-openapi.yaml` | 3.0.0 | 12/12 | 148/148 | sí |
| `emiratos-nebras/v2.1-errata2/uae-confirmation-of-payee-openapi.yaml` | 3.0.0 | 2/2 | 32/32 | sí |
| `emiratos-nebras/v2.1-errata2/uae-webhook-template-openapi.yaml` | 3.0.0 | 1/1 | 128/128 | sí |
| `emiratos-nebras/v2.1-errata3/uae-authorization-endpoints-openapi.yaml` | 3.0.0 | 2/2 | 138/138 | sí |
| `emiratos-nebras/v2.1-errata3/uae-bank-initiation-openapi.yaml` | 3.0.0 | 12/12 | 157/157 | sí |
| `emiratos-nebras/v2.1-errata3/uae-insurance-openapi.yaml` | 3.0.0 | 52/52 | 276/276 | sí |
| `india-rebit/AA_2_1_0.yaml` | 2.0 | 12/12 | 0/0 | no (Swagger 2: los modelos están en definitions y el parser no los lee.) |
| `eslovaquia-vub/vub-psd2-api_1.3.12_2024-08-23.yaml` | 3.0.1 | 27/27 | 331/331 | sí |
| `mexico-cnbv/atm_open_data_specification-1.0.0.json` | 2.0 | 2/2 | 0/0 | sí |
| `bian/release14.0.0/semantic-apis/oas3 /yamls/SavingsAccount.yaml` | 3.0.1 | 34/34 | 251/251 | sí |
| `bian/release14.0.0/semantic-apis/oas3 /yamls/CurrentAccount.yaml` | 3.0.1 | 34/34 | 256/256 | sí |
| `bian/release14.0.0/semantic-apis/oas3 /yamls/PaymentOrderInitiation.yaml` | 3.0.1 | 7/7 | 137/137 | sí |

## Instancias del protocolo 2

Cada fila es un archivo entero contra un Service Domain. La operación sin par entra en E como 0. T1 y T2 comparten el YAML de cuentas del Reino Unido. T4 y T5 comparten el XS2A. T6 y T7 comparten el AIS. T9 y T10 comparten STET. T11 y T12 comparten Chequia. T13 y T14 comparten Australia.

| ID | Contrato | BIAN | Ops | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|---|---|---|
| T1 | `reino-unido/account-info-openapi.yaml` | SavingsAccount.yaml | 29 | 3 | 0.17 | 0.61 | 0.06 | 0.30 | 0.32 | Nula |
| T2 | `reino-unido/account-info-openapi.yaml` | CurrentAccount.yaml | 29 | 3 | 0.17 | 0.62 | 0.06 | 0.30 | 0.33 | Nula |
| T3 | `reino-unido/payment-initiation-openapi.yaml` | PaymentOrderInitiation.yaml | 41 | 0 | 0.00 | — | 0.00 | 0.00 | 0.00 | Nula |
| T4 | `berlin-group-xs2a/core/psd2-api_v1.3.16-2025-11-27.openapi.yaml` | SavingsAccount.yaml | 45 | 4 | 0.10 | 0.43 | 0.05 | 0.40 | 0.29 | Nula |
| T5 | `berlin-group-xs2a/core/psd2-api_v1.3.16-2025-11-27.openapi.yaml` | PaymentOrderInitiation.yaml | 45 | 0 | 0.00 | — | 0.00 | 0.00 | 0.00 | Nula |
| T6 | `berlin-group-openfinance/core/BG_oFA_AIS_v2.4.1_20260713.openapi.yaml` | SavingsAccount.yaml | 9 | 4 | 0.11 | 0.42 | 0.25 | 0.40 | 0.36 | Nula |
| T7 | `berlin-group-openfinance/core/BG_oFA_AIS_v2.4.1_20260713.openapi.yaml` | CurrentAccount.yaml | 9 | 4 | 0.12 | 0.42 | 0.25 | 0.40 | 0.36 | Nula |
| T8 | `berlin-group-openfinance/core/BG_oFA_PIS_v2.4.1_20260713.openapi.yaml` | PaymentOrderInitiation.yaml | 12 | 0 | 0.00 | — | 0.00 | 0.00 | 0.00 | Nula |
| T9 | `francia-stet/stetpsd2api-1.6.3.2.final-oas3.json` | SavingsAccount.yaml | 15 | 1 | 0.02 | 0.49 | 0.04 | 0.10 | 0.21 | Nula |
| T10 | `francia-stet/stetpsd2api-1.6.3.2.final-oas3.json` | PaymentOrderInitiation.yaml | 15 | 1 | 0.02 | 0.43 | 0.02 | 0.25 | 0.23 | Nula |
| T11 | `chequia-cobs/COBS_RuleBook_AISP_PISP_V09.0.0.0.yaml` | SavingsAccount.yaml | 50 | 1 | 0.03 | 0.38 | 0.01 | 0.10 | 0.16 | Nula |
| T12 | `chequia-cobs/COBS_RuleBook_AISP_PISP_V09.0.0.0.yaml` | PaymentOrderInitiation.yaml | 50 | 0 | 0.00 | — | 0.00 | 0.00 | 0.00 | Nula |
| T13 | `australia-cdr/cds_banking.json` | SavingsAccount.yaml | 19 | 2 | 0.04 | 0.43 | 0.06 | 0.20 | 0.23 | Nula |
| T14 | `australia-cdr/cds_banking.json` | PaymentOrderInitiation.yaml | 19 | 0 | 0.00 | — | 0.00 | 0.00 | 0.00 | Nula |

PolishAPI 3.0 y el Swagger 2 de STET no entran a la tabla de score si el parser no los firma: sus modelos no están en `components.schemas`. Nueva Zelanda, Baréin, Nebras, India, VÚB y los cajeros de la CNBV se firman en la tabla de arriba y no arman instancia.
