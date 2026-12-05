# Alineación con BIAN v14

Fecha: 2026-12-05T05:40:34Z

Referencia: commit `b58bf4c2c300dd018afc084e9bb24b7adaaa3500`, 242 Service Domains con operaciones firmadas, 16 YAML sin operaciones fuera del score.

Cada archivo se firma con el parser de la tesis. Si firma, se calcula S, E, C y AlignmentScore = (S+E+C)/3 contra cada Service Domain de la referencia que tiene operaciones y que el parser firmó. Se informa el de mayor E. Si empatan E y AlignmentScore, se informan los dos. Los niveles (Alta 0,80, Media 0,60, Baja 0,40; por debajo, Nula) siguen siendo convención. No hay etiquetas, ni F1, ni kappa. Varios archivos no se promedian.

E usa los pesos del protocolo 2: 0,25 recurso, 0,10 acción, 0,20 ruta, 0,15 verbo, 0,15 profundidad y 0,15 esquema. Esos pesos no salen de etiquetas. La puerta de ruta mira la cabeza del dominio, no todos los tokens del nombre compuesto. S léxico es Jaccard y TF-IDF. S MiniLM puntúa los mismos pares y no abre otros. C es la fracción de tags CR - y BQ - del dominio que recibió al menos un par.

## `australia-cdr/cds_banking.json`

CDR Banking API 1.36.0. OpenAPI 3.0.3. 19 operaciones. Dominios con al menos un par: 9.

Se informa DirectDebit.yaml: AlignmentScore 0.33, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| DirectDebit.yaml | 3/19 | 0.00 | 0.23 | 0.10 | 0.67 | 0.33 | Nula |
| VirtualAccount.yaml | 3/19 | 0.16 | 0.49 | 0.10 | 0.33 | 0.31 | Nula |
| InternalBankAccount.yaml | 2/19 | 0.07 | 0.41 | 0.07 | 0.50 | 0.33 | Nula |
| InvestmentAccount.yaml | 2/19 | 0.04 | 0.36 | 0.06 | 0.40 | 0.28 | Nula |
| CurrentAccount.yaml | 2/19 | 0.08 | 0.54 | 0.06 | 0.20 | 0.27 | Nula |

Pares de DirectDebit.yaml:

- `GET /banking/accounts/{accountId}/direct-debits` → `RetrieveReporting` (E 0.66, S léxico 0.00, S MiniLM 0.18)
- `GET /banking/accounts/direct-debits` → `RetrievePaymentBatch` (E 0.63, S léxico 0.00, S MiniLM 0.33)
- `POST /banking/accounts/direct-debits` → `InitiateReporting` (E 0.65, S léxico 0.00, S MiniLM 0.19)

## `barein/cuentas-transacciones.yaml`

Account and Transaction API Specification 1.0. OpenAPI 3.0.0. 28 operaciones. Dominios con al menos un par: 15.

Se informa VirtualAccount.yaml: AlignmentScore 0.31, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| VirtualAccount.yaml | 5/28 | 0.16 | 0.39 | 0.09 | 0.44 | 0.31 | Nula |
| SavingsAccount.yaml | 3/28 | 0.08 | 0.52 | 0.06 | 0.30 | 0.29 | Nula |
| CurrentAccount.yaml | 3/28 | 0.08 | 0.50 | 0.06 | 0.30 | 0.29 | Nula |
| DirectDebit.yaml | 2/28 | 0.18 | 0.42 | 0.05 | 0.67 | 0.38 | Nula |
| StandingOrder.yaml | 2/28 | 0.32 | 0.61 | 0.05 | 1.00 | 0.55 | Baja |

El score más alto de la tabla es StandingOrder.yaml (0.55). No se informa: su E es menor.

Pares de VirtualAccount.yaml:

- `GET /accounts` → `Retrieve` (E 0.59, S léxico 0.16, S MiniLM 0.56)
- `GET /accounts/{AccountId}` → `RetrieveCharge` (E 0.56, S léxico 0.00, S MiniLM 0.30)
- `GET /accounts/{AccountId}/direct-debits` → `RetrieveDirectDebit` (E 0.68, S léxico 0.34, S MiniLM 0.56)
- `GET /direct-debits` → `CaptureDirectDebit` (E 0.26, S léxico 0.28, S MiniLM 0.49)
- `GET /accounts/{AccountId}/future-dated-payments` → `RetrievePayment` (E 0.56, S léxico 0.00, S MiniLM 0.05)

## `barein/eventos-aspsp.yaml`

Events API Specification - ASPSP Endpoints 1.0. OpenAPI 3.0.0. 5 operaciones. Dominios con al menos un par: 1.

Se informa PromotionalEvents.yaml: AlignmentScore 0.28, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| PromotionalEvents.yaml | 1/5 | 0.27 | 0.48 | 0.11 | 0.25 | 0.28 | Nula |

Pares de PromotionalEvents.yaml:

- `POST /events` → `Create` (E 0.57, S léxico 0.27, S MiniLM 0.48)

## `barein/eventos-tpp.yaml`

Event Notification API Specification - TPP Endpoints 1.0. OpenAPI 3.0.0. 1 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `barein/pagos-parte-ii.yaml`

Payment Initiation API - Part II 1.0. OpenAPI 3.0.0. 16 operaciones. Dominios con al menos un par: 4.

Se informa StandingOrder.yaml: AlignmentScore 0.61, nivel Media.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| StandingOrder.yaml | 10/16 | 0.23 | 0.54 | 0.28 | 1.00 | 0.61 | Media |
| ProcessingOrder.yaml | 4/16 | 0.15 | 0.45 | 0.13 | 1.00 | 0.53 | Baja |
| MarketOrder.yaml | 4/16 | 0.13 | 0.46 | 0.13 | 0.40 | 0.33 | Nula |
| ServicingOrder.yaml | 4/16 | 0.13 | 0.44 | 0.11 | 1.00 | 0.52 | Baja |

Con los otros pesos, StandingOrder.yaml queda en 0.55 Baja, 0.55 Baja.

Pares de StandingOrder.yaml:

- `POST /domestic-standing-order-consents` → `Initiate` (E 0.52, S léxico 0.20, S MiniLM 0.39)
- `GET /domestic-standing-order-consents/{ConsentId}` → `Retrieve` (E 0.54, S léxico 0.17, S MiniLM 0.41)
- `POST /domestic-standing-orders` → `InitiateStandingOrderPayment` (E 0.58, S léxico 0.23, S MiniLM 0.53)
- `GET /domestic-standing-orders/{DomesticStandingOrderId}` → `Control` (E 0.38, S léxico 0.21, S MiniLM 0.57)
- `GET /domestic-standing-orders/{DomesticStandingOrderId}/payment-details` → `RetrieveStandingOrderPayment` (E 0.61, S léxico 0.51, S MiniLM 0.91)
- `POST /international-standing-order-consents` → `Exchange` (E 0.35, S léxico 0.12, S MiniLM 0.45)
- `GET /international-standing-order-consents/{ConsentId}` → `Execute` (E 0.28, S léxico 0.13, S MiniLM 0.42)
- `POST /international-standing-orders` → `Request` (E 0.46, S léxico 0.11, S MiniLM 0.50)
- `GET /international-standing-orders/{InternationalStandingOrderPaymentId}` → `ExchangeStandingOrderPayment` (E 0.38, S léxico 0.24, S MiniLM 0.62)
- `GET /international-standing-orders/{InternationalStandingOrderPaymentId}/payment-details` → `UpdateStandingOrderPayment` (E 0.34, S léxico 0.36, S MiniLM 0.61)

## `barein/pagos.yaml`

Payment Initiation API 1.0. OpenAPI 3.0.0. 28 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `barein/productos.yaml`

Sharing Product Details 1.0. OpenAPI 3.0.0. 1 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `berlin-group-openfinance/core/BG_oFA_AIS_v2.4.1_20260713.openapi.yaml`

openFinance API Framework XS2A API as PSD2 Interface Implementation Guidelines - Account Information Service 2.4.1. OpenAPI 3.0.1. 9 operaciones. Dominios con al menos un par: 7.

Se informa SavingsAccount.yaml: AlignmentScore 0.36, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| SavingsAccount.yaml | 4/9 | 0.11 | 0.42 | 0.25 | 0.40 | 0.36 | Nula |
| CurrentAccount.yaml | 4/9 | 0.12 | 0.42 | 0.25 | 0.40 | 0.36 | Nula |
| VirtualAccount.yaml | 4/9 | 0.11 | 0.29 | 0.25 | 0.44 | 0.33 | Nula |
| InvestmentAccount.yaml | 4/9 | 0.08 | 0.39 | 0.25 | 0.80 | 0.48 | Baja |
| CorporateCurrentAccount.yaml | 4/9 | 0.12 | 0.42 | 0.25 | 0.40 | 0.36 | Nula |

El score más alto de la tabla es InvestmentAccount.yaml (0.48). No se informa: su E es menor.

Pares de SavingsAccount.yaml:

- `GET /v2/accounts` → `Retrieve` (E 0.60, S léxico 0.03, S MiniLM 0.44)
- `GET /v2/accounts/{account-id}` → `RetrieveInterest` (E 0.55, S léxico 0.17, S MiniLM 0.60)
- `GET /v2/card-accounts` → `RetrieveCharge` (E 0.54, S léxico 0.10, S MiniLM 0.39)
- `GET /v2/card-accounts/{account-id}` → `RetrieveSweep` (E 0.54, S léxico 0.14, S MiniLM 0.27)

## `berlin-group-openfinance/core/BG_oFA_BASK_v2.4_20260713.openapi.yaml`

openFinance API Framework Implementation Guidelines Protocol Functions and Security Measures for V2.x- Signing Basket API 2.4. OpenAPI 3.0.1. 8 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `berlin-group-openfinance/core/BG_oFA_Consent_v2.1_20260713.openapi.yaml`

Consent API for V2.x 2.1. OpenAPI 3.0.1. 14 operaciones. Dominios con al menos un par: 8.

Se informa ArchiveServices.yaml: AlignmentScore 0.25, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| ArchiveServices.yaml | 2/14 | 0.09 | 0.40 | 0.09 | 0.25 | 0.25 | Nula |
| DocumentServices.yaml | 2/14 | 0.19 | 0.53 | 0.09 | 1.00 | 0.54 | Baja |
| PointofService.yaml | 2/14 | 0.00 | 0.26 | 0.09 | 0.33 | 0.23 | Nula |
| ConsumerAdvisoryServices.yaml | 2/14 | 0.00 | 0.14 | 0.08 | 0.20 | 0.14 | Nula |
| CorporateTrustServices.yaml | 2/14 | 0.00 | 0.12 | 0.08 | 0.17 | 0.13 | Nula |

El score más alto de la tabla es DocumentServices.yaml (0.54). No se informa: su E es menor.

Pares de ArchiveServices.yaml:

- `POST /v2/consents/document-services` → `InitiateDocumentCapture` (E 0.63, S léxico 0.07, S MiniLM 0.34)
- `GET /v2/consents/document-services/{consentId}` → `NotifyDocumentCapture` (E 0.64, S léxico 0.11, S MiniLM 0.46)

## `berlin-group-openfinance/core/BG_oFA_PIIS_v2.4.1_20260713.openapi.yaml`

openFinance API Framework XS2A API as PSD2 Interface Implementation Guidelines - Confirmation of Funds Service 2.4.1. OpenAPI 3.0.1. 1 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `berlin-group-openfinance/core/BG_oFA_PIS_v2.4.1_20260713.openapi.yaml`

openFinance API Framework XS2A API as PSD2 Interface Implementation Guidelines - Payment Initiation Service 2.4.1. OpenAPI 3.0.1. 12 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `berlin-group-openfinance/core/BG_oFA_PUSH_v2.4_20260713.openapi.yaml`

openFinance API Framework Implementation Guidelines Protocol Functions and Security Measures for V2.x - Resource Status Notification 2.4. OpenAPI 3.0.1. 1 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `berlin-group-openfinance/diccionario/BG_oFA_dataDictionary_v2.4.0_20260713.openapi.yaml`

No se puntúa. Sin operaciones: no entra al score.

## `berlin-group-openfinance/extendida/BG_oFA_Admin_v1.1_20260713.openapi.yaml`

openFinance API Framework Implementation Guidelines Administrative Services 1.1. OpenAPI 3.0.1. 5 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `berlin-group-openfinance/extendida/BG_oFA_DigitalCheques_v1.0.0_20261201.openapi.yaml`

Digital Cheques 1.0.0. OpenAPI 3.0.1. 7 operaciones. Dominios con al menos un par: 2.

Se informa Collections.yaml: AlignmentScore 0.17, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| Collections.yaml | 1/7 | 0.02 | 0.28 | 0.08 | 0.17 | 0.17 | Nula |
| CardCollections.yaml | 1/7 | 0.05 | 0.52 | 0.08 | 0.20 | 0.27 | Nula |

El score más alto de la tabla es CardCollections.yaml (0.27). No se informa: su E es menor.

Pares de Collections.yaml:

- `POST /cheque-collections` → `Initiate` (E 0.54, S léxico 0.02, S MiniLM 0.28)

## `berlin-group-openfinance/extendida/BG_oFA_Discovery_v1.2_20260713.openapi.yaml`

openFinance API Framework Implementation Guidelines for Discovery Services 1.2. OpenAPI 3.0.1. 6 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `berlin-group-openfinance/extendida/BG_oFA_Document_v1.0_20260713.openapi.yaml`

openFinance API Framework Implementation Guidelines Document Services 1.0. OpenAPI 3.0.1. 4 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `berlin-group-openfinance/extendida/BG_oFA_Mandates_v2.0_20260713.openapi.yaml`

openFinance API Framework Implementation Guidelines Mandate Services 2.0. OpenAPI 3.0.1. 8 operaciones. Dominios con al menos un par: 2.

Se informa ServicingMandate.yaml: AlignmentScore 0.40, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| ServicingMandate.yaml | 3/8 | 0.08 | 0.46 | 0.23 | 0.50 | 0.40 | Nula |
| DirectDebitMandate.yaml | 3/8 | 0.08 | 0.44 | 0.22 | 0.50 | 0.39 | Nula |

Con los otros pesos, ServicingMandate.yaml queda en 0.40 Baja, 0.36 Nula.

Pares de ServicingMandate.yaml:

- `POST /v2/mandates` → `Evaluate` (E 0.64, S léxico 0.05, S MiniLM 0.42)
- `GET /v2/mandates/{resourceId}` → `Retrieve` (E 0.64, S léxico 0.09, S MiniLM 0.45)
- `DELETE /v2/mandates/{resourceId}` → `Update` (E 0.57, S léxico 0.09, S MiniLM 0.53)

## `berlin-group-openfinance/extendida/BG_oFA_PushAIS_Notification_v2.3_20260713.openapi.yaml`

openFinance API Framework Implementation Guidelines for Extended Services Push Account Information Services 2.3. OpenAPI 3.0.1. 4 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `berlin-group-openfinance/extendida/BG_oFA_PushAIS_Subscription_v2.3_20260713.openapi.yaml`

openFinance API Framework Implementation Guidelines for Extended Services Push Account Information Services 2.3. OpenAPI 3.0.1. 13 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `berlin-group-openfinance/extendida/BG_oFA_RTP_v2.2_20260522.openapi.yaml`

Request to Pay Services API for V2.x 2.2. OpenAPI 3.0.1. 8 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `berlin-group-openfinance/extendida/BG_oFA_VOP_v1.1_20260713.openapi.yaml`

openFinance API Framework Extended Services Verification of Party (VOP) 1.1. OpenAPI 3.0.1. 5 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `berlin-group-openfinance/extendida/BG_oFA_XAIS_v2.2_20260713.openapi.yaml`

openFinance API Framework Extended Account Information Services 2.2. OpenAPI 3.0.1. 21 operaciones. Dominios con al menos un par: 19.

Se informa Loan.yaml: AlignmentScore 0.28, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| Loan.yaml | 2/21 | 0.16 | 0.52 | 0.06 | 0.25 | 0.28 | Nula |
| MarketOrder.yaml | 2/21 | 0.11 | 0.50 | 0.06 | 0.40 | 0.32 | Nula |
| InternalBankAccount.yaml | 2/21 | 0.06 | 0.28 | 0.06 | 0.50 | 0.28 | Nula |
| InvestmentAccount.yaml | 2/21 | 0.21 | 0.39 | 0.05 | 0.40 | 0.28 | Nula |
| SyndicatedLoan.yaml | 2/21 | 0.11 | 0.35 | 0.05 | 0.40 | 0.27 | Nula |

El score más alto de la tabla es MarketOrder.yaml (0.32). No se informa: su E es menor.

Pares de Loan.yaml:

- `GET /v2/loans` → `Retrieve` (E 0.63, S léxico 0.09, S MiniLM 0.46)
- `GET /v2/loans/{account-id}` → `RetrieveInterest` (E 0.54, S léxico 0.23, S MiniLM 0.58)

## `berlin-group-openfinance/extendida/BG_oFA_XPIS_v2.2_20260713.openapi.yaml`

openFinance API Framework XS2A API as PSD2 Interface Implementation Guidelines - Extended Payment Initiation Service 2.2. OpenAPI 3.0.1. 21 operaciones. Dominios con al menos un par: 1.

Se informa PaymentOrderInitiation.yaml: AlignmentScore 0.55, nivel Baja.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| PaymentOrderInitiation.yaml | 6/21 | 0.08 | 0.51 | 0.15 | 1.00 | 0.55 | Baja |

Pares de PaymentOrderInitiation.yaml:

- `POST /v2/{extended-payment-service1}/{payment-product}/{paymentId}/initiations` → `ExchangeOrderInitiation` (E 0.40, S léxico 0.07, S MiniLM 0.52)
- `POST /v2/{extended-payment-service3}/{payment-product}/{paymentId}/initiations` → `Retrieve` (E 0.37, S léxico 0.06, S MiniLM 0.49)
- `POST /v2/{extended-payment-service4}/{payment-product}/{paymentId}/initiations` → `Initiate` (E 0.62, S léxico 0.04, S MiniLM 0.68)
- `DELETE /v2/{extended-payment-service4}/{payment-product}/{paymentId}/initiations/{initiationId}` → `Update` (E 0.54, S léxico 0.08, S MiniLM 0.45)
- `GET /v2/{extended-payment-service6}/{payment-product}/{paymentId}/initiations` → `RetrieveCompliance` (E 0.57, S léxico 0.05, S MiniLM 0.43)
- `GET /v2/{extended-payment-service6}/{payment-product}/{paymentId}/initiations/{initiationId}` → `RetrieveConfirmation` (E 0.58, S léxico 0.16, S MiniLM 0.52)

## `berlin-group-xs2a/core/psd2-api_v1.3.16-2025-11-27.openapi.yaml`

NextGenPSD2 XS2A Framework 1.3.16_2025-11-27. OpenAPI 3.0.1. 45 operaciones. Dominios con al menos un par: 7.

Se informa InvestmentAccount.yaml: AlignmentScore 0.39, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| InvestmentAccount.yaml | 4/45 | 0.06 | 0.31 | 0.05 | 0.80 | 0.39 | Nula |
| SavingsAccount.yaml | 4/45 | 0.10 | 0.43 | 0.05 | 0.40 | 0.29 | Nula |
| CurrentAccount.yaml | 4/45 | 0.10 | 0.43 | 0.05 | 0.40 | 0.29 | Nula |
| VirtualAccount.yaml | 4/45 | 0.07 | 0.30 | 0.05 | 0.44 | 0.26 | Nula |
| CorporateCurrentAccount.yaml | 4/45 | 0.10 | 0.42 | 0.05 | 0.40 | 0.29 | Nula |

Pares de InvestmentAccount.yaml:

- `GET /v1/accounts` → `RetrieveDeposit` (E 0.57, S léxico 0.03, S MiniLM 0.33)
- `GET /v1/accounts/{account-id}` → `Retrieve` (E 0.59, S léxico 0.07, S MiniLM 0.39)
- `GET /v1/card-accounts` → `RetrieveDebitandCredit` (E 0.56, S léxico 0.00, S MiniLM 0.24)
- `GET /v1/card-accounts/{account-id}` → `RetrieveCharge` (E 0.54, S léxico 0.16, S MiniLM 0.28)

## `berlin-group-xs2a/extendida/psd2-api-ais-single-cards_v1.3.0_2021-06-30.openapi.yaml`

NextGenPSD2 XS2A Framework Implementation Guidelines Extended Services AIS for Single Cards 1.3.0_2021-06-30. OpenAPI 3.0.1. 4 operaciones. Dominios con al menos un par: 1.

Se informa CreditCard.yaml: AlignmentScore 0.33, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| CreditCard.yaml | 2/4 | 0.10 | 0.44 | 0.30 | 0.25 | 0.33 | Nula |

Pares de CreditCard.yaml:

- `GET /v1/cards` → `Retrieve` (E 0.62, S léxico 0.04, S MiniLM 0.49)
- `GET /v1/cards/{card-id}` → `RetrieveCharge` (E 0.58, S léxico 0.16, S MiniLM 0.39)

## `berlin-group-xs2a/extendida/psd2-api-confirmation-of-funds-consent_v2.0_2019-06-07.openapi.yaml`

NextGenPSD2 XS2A Framework 2.0 Mar 1st 2019. OpenAPI 3.0.1. 4 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `berlin-group-xs2a/extendida/psd2-api-securitiesAIS_v1.0.0_2024-10-31.openapi.yaml`

openFinance API Framework Implementation Guidelines for Extended Services AIS for Securities Accounts 1.0. OpenAPI 3.0.1. 7 operaciones. Dominios con al menos un par: 12.

Se informa MarketOrder.yaml: AlignmentScore 0.36, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| MarketOrder.yaml | 2/7 | 0.12 | 0.50 | 0.17 | 0.40 | 0.36 | Nula |
| InternalBankAccount.yaml | 2/7 | 0.07 | 0.35 | 0.17 | 0.50 | 0.34 | Nula |
| InvestmentAccount.yaml | 2/7 | 0.18 | 0.37 | 0.16 | 0.40 | 0.31 | Nula |
| CurrentAccount.yaml | 2/7 | 0.19 | 0.48 | 0.16 | 0.20 | 0.28 | Nula |
| SavingsAccount.yaml | 2/7 | 0.19 | 0.47 | 0.16 | 0.20 | 0.28 | Nula |

Pares de MarketOrder.yaml:

- `GET /v1/securities-accounts/{securities-account-id}/orders` → `RetrieveConfirmation` (E 0.60, S léxico 0.08, S MiniLM 0.51)
- `GET /v1/securities-accounts/{securities-account-id}/orders/{orderId}` → `RetrieveQuote` (E 0.60, S léxico 0.15, S MiniLM 0.50)

## `berlin-group-xs2a/extendida/psd2-api-trusted_beneficiaries_v1.0.0_2020-05-19v1.openapi.yaml`

NextGenPSD2 XS2A Framework 1.0.0_2020-05-06v2. OpenAPI 3.0.1. 1 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `bian-pin.json`

No se puntúa. Sin operaciones: no entra al score.

## `chequia-cobs/COBS_RuleBook_AISP_PISP_V09.0.0.0.yaml`

Czech Open Banking Standard 9.0.0. OpenAPI 3.0.1. 50 operaciones. Dominios con al menos un par: 11.

Se informa VirtualAccount.yaml: AlignmentScore 0.27, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| VirtualAccount.yaml | 8/50 | 0.15 | 0.51 | 0.08 | 0.22 | 0.27 | Nula |
| StandingOrder.yaml | 4/50 | 0.12 | 0.57 | 0.03 | 0.50 | 0.37 | Nula |
| DirectDebit.yaml | 2/50 | 0.08 | 0.40 | 0.02 | 0.33 | 0.25 | Nula |
| InvestmentAccount.yaml | 1/50 | 0.03 | 0.37 | 0.01 | 0.20 | 0.20 | Nula |
| CurrentAccount.yaml | 1/50 | 0.03 | 0.41 | 0.01 | 0.10 | 0.17 | Nula |

El score más alto de la tabla es StandingOrder.yaml (0.37). No se informa: su E es menor.

Pares de VirtualAccount.yaml:

- `GET /my/accounts` → `Retrieve` (E 0.60, S léxico 0.10, S MiniLM 0.43)
- `GET /my/accounts/{id}/directdebits` → `RetrieveDirectDebit` (E 0.60, S léxico 0.14, S MiniLM 0.53)
- `POST /my/accounts/{id}/directdebits` → `InitiateDirectDebit` (E 0.60, S léxico 0.31, S MiniLM 0.55)
- `GET /my/accounts/{id}/directdebits/{mandateIdentification}` → `CaptureDirectDebit` (E 0.35, S léxico 0.09, S MiniLM 0.39)
- `PUT /my/accounts/{id}/directdebits/{mandateIdentification}` → `ControlDirectDebit` (E 0.60, S léxico 0.23, S MiniLM 0.52)
- `DELETE /my/accounts/{id}/directdebits/{mandateIdentification}` → `GrantDirectDebit` (E 0.52, S léxico 0.06, S MiniLM 0.42)
- `POST /my/accounts/{id}/directdebits/{mandateIdentification}/sign/{signId}` → `UpdateDirectDebit` (E 0.36, S léxico 0.17, S MiniLM 0.63)
- `PUT /my/accounts/{id}/directdebits/{mandateIdentification}/sign/{signId}` → `RequestDirectDebit` (E 0.53, S léxico 0.09, S MiniLM 0.61)

## `emiratos-nebras/v2.1/uae-account-information-openapi.yaml`

UAE Account Information API v2.1. OpenAPI 3.0.0. 15 operaciones. Dominios con al menos un par: 16.

Se informa VirtualAccount.yaml: AlignmentScore 0.33, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| VirtualAccount.yaml | 4/15 | 0.14 | 0.39 | 0.16 | 0.44 | 0.33 | Nula |
| CurrentAccount.yaml | 3/15 | 0.09 | 0.44 | 0.12 | 0.30 | 0.29 | Nula |
| SavingsAccount.yaml | 3/15 | 0.09 | 0.44 | 0.12 | 0.30 | 0.28 | Nula |
| CorporateCurrentAccount.yaml | 3/15 | 0.09 | 0.43 | 0.11 | 0.30 | 0.28 | Nula |
| InvestmentAccount.yaml | 2/15 | 0.06 | 0.37 | 0.08 | 0.40 | 0.28 | Nula |

Pares de VirtualAccount.yaml:

- `GET /accounts` → `Retrieve` (E 0.59, S léxico 0.15, S MiniLM 0.47)
- `GET /accounts/{AccountId}` → `RetrieveCharge` (E 0.56, S léxico 0.09, S MiniLM 0.25)
- `GET /accounts/{AccountId}/direct-debits` → `RetrieveDirectDebit` (E 0.68, S léxico 0.24, S MiniLM 0.61)
- `GET /accounts/{AccountId}/scheduled-payments` → `RetrievePayment` (E 0.60, S léxico 0.08, S MiniLM 0.25)

## `emiratos-nebras/v2.1/uae-account-opening-service-initiation-openapi.yaml`

UAE Account Opening API v2.1. OpenAPI 3.0.0. 3 operaciones. Dominios con al menos un par: 7.

Se informa CurrentAccount.yaml: AlignmentScore 0.30, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| CurrentAccount.yaml | 1/3 | 0.05 | 0.61 | 0.18 | 0.10 | 0.30 | Nula |
| VirtualAccount.yaml | 1/3 | 0.02 | 0.52 | 0.18 | 0.11 | 0.27 | Nula |
| SavingsAccount.yaml | 1/3 | 0.05 | 0.53 | 0.18 | 0.10 | 0.27 | Nula |
| InvestmentAccount.yaml | 1/3 | 0.05 | 0.40 | 0.18 | 0.20 | 0.26 | Nula |
| InternalBankAccount.yaml | 1/3 | 0.05 | 0.52 | 0.18 | 0.50 | 0.40 | Nula |

El score más alto de la tabla es InternalBankAccount.yaml (0.40). No se informa: su E es menor.

Pares de CurrentAccount.yaml:

- `POST /accounts` → `Initiate` (E 0.55, S léxico 0.05, S MiniLM 0.61)

## `emiratos-nebras/v2.1/uae-atm-openapi.yaml`

UAE ATM API v2.1. OpenAPI 3.0.0. 1 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `emiratos-nebras/v2.1/uae-authorization-endpoints-openapi.yaml`

UAE Authorization Endpoints API v2.1. OpenAPI 3.0.0. 2 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `emiratos-nebras/v2.1/uae-bank-initiation-openapi.yaml`

UAE Payment API v2.1. OpenAPI 3.0.0. 12 operaciones. Dominios con al menos un par: 1.

Se informa PaymentOrderInitiation.yaml: AlignmentScore 0.36, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| PaymentOrderInitiation.yaml | 2/12 | 0.22 | 0.75 | 0.09 | 0.25 | 0.36 | Nula |

Con los otros pesos, PaymentOrderInitiation.yaml queda en 0.45 Baja, 0.27 Nula.

Pares de PaymentOrderInitiation.yaml:

- `POST /payments` → `Initiate` (E 0.52, S léxico 0.19, S MiniLM 0.74)
- `GET /payments/{PaymentId}` → `Retrieve` (E 0.54, S léxico 0.25, S MiniLM 0.76)

## `emiratos-nebras/v2.1/uae-confirmation-of-payee-openapi.yaml`

UAE Confirmation of Payee API v2.1. OpenAPI 3.0.0. 2 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `emiratos-nebras/v2.1/uae-fx-service-initiation-openapi.yaml`

UAE FX API v2.1. OpenAPI 3.0.0. 4 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `emiratos-nebras/v2.1/uae-insurance-openapi.yaml`

UAE Insurance API v2.1. OpenAPI 3.0.0. 52 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `emiratos-nebras/v2.1/uae-product-openapi.yaml`

UAE Product API v2.1. OpenAPI 3.0.0. 2 operaciones. Dominios con al menos un par: 1.

Se informa SalesProduct.yaml: AlignmentScore 0.40, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| SalesProduct.yaml | 1/2 | 0.14 | 0.40 | 0.29 | 0.50 | 0.40 | Nula |

Pares de SalesProduct.yaml:

- `GET /products` → `Retrieve` (E 0.59, S léxico 0.14, S MiniLM 0.40)

## `emiratos-nebras/v2.1/uae-webhook-template-openapi.yaml`

UAE Webhook Template v2.1. OpenAPI 3.0.0. 1 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `emiratos-nebras/v2.1-errata1/uae-fx-service-initiation-openapi.yaml`

UAE FX API v2.1-errata1. OpenAPI 3.0.0. 4 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `emiratos-nebras/v2.1-errata1/uae-insurance-openapi.yaml`

UAE Insurance API v2.1-errata1. OpenAPI 3.0.0. 52 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `emiratos-nebras/v2.1-errata2/uae-account-information-openapi.yaml`

UAE Account Information API v2.1-errata2. OpenAPI 3.0.0. 15 operaciones. Dominios con al menos un par: 16.

Se informa VirtualAccount.yaml: AlignmentScore 0.33, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| VirtualAccount.yaml | 4/15 | 0.14 | 0.39 | 0.16 | 0.44 | 0.33 | Nula |
| CurrentAccount.yaml | 3/15 | 0.09 | 0.44 | 0.12 | 0.30 | 0.29 | Nula |
| SavingsAccount.yaml | 3/15 | 0.09 | 0.44 | 0.12 | 0.30 | 0.28 | Nula |
| CorporateCurrentAccount.yaml | 3/15 | 0.09 | 0.43 | 0.11 | 0.30 | 0.28 | Nula |
| InvestmentAccount.yaml | 2/15 | 0.06 | 0.37 | 0.08 | 0.40 | 0.28 | Nula |

Pares de VirtualAccount.yaml:

- `GET /accounts` → `Retrieve` (E 0.59, S léxico 0.15, S MiniLM 0.47)
- `GET /accounts/{AccountId}` → `RetrieveCharge` (E 0.56, S léxico 0.09, S MiniLM 0.25)
- `GET /accounts/{AccountId}/direct-debits` → `RetrieveDirectDebit` (E 0.68, S léxico 0.24, S MiniLM 0.61)
- `GET /accounts/{AccountId}/scheduled-payments` → `RetrievePayment` (E 0.60, S léxico 0.08, S MiniLM 0.25)

## `emiratos-nebras/v2.1-errata2/uae-authorization-endpoints-openapi.yaml`

UAE Authorization Endpoints API v2.1-errata2. OpenAPI 3.0.0. 2 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `emiratos-nebras/v2.1-errata2/uae-bank-initiation-openapi.yaml`

UAE Payment API v2.1-errata2. OpenAPI 3.0.0. 12 operaciones. Dominios con al menos un par: 1.

Se informa PaymentOrderInitiation.yaml: AlignmentScore 0.36, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| PaymentOrderInitiation.yaml | 2/12 | 0.22 | 0.75 | 0.09 | 0.25 | 0.36 | Nula |

Con los otros pesos, PaymentOrderInitiation.yaml queda en 0.45 Baja, 0.27 Nula.

Pares de PaymentOrderInitiation.yaml:

- `POST /payments` → `Initiate` (E 0.52, S léxico 0.19, S MiniLM 0.74)
- `GET /payments/{PaymentId}` → `Retrieve` (E 0.54, S léxico 0.25, S MiniLM 0.76)

## `emiratos-nebras/v2.1-errata2/uae-confirmation-of-payee-openapi.yaml`

UAE Confirmation of Payee API v2.1-errata2. OpenAPI 3.0.0. 2 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `emiratos-nebras/v2.1-errata2/uae-webhook-template-openapi.yaml`

UAE Webhook Template v2.1-errata2. OpenAPI 3.0.0. 1 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `emiratos-nebras/v2.1-errata3/uae-authorization-endpoints-openapi.yaml`

UAE Authorization Endpoints API v2.1-errata3. OpenAPI 3.0.0. 2 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `emiratos-nebras/v2.1-errata3/uae-bank-initiation-openapi.yaml`

UAE Payment API v2.1-errata3. OpenAPI 3.0.0. 12 operaciones. Dominios con al menos un par: 1.

Se informa PaymentOrderInitiation.yaml: AlignmentScore 0.36, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| PaymentOrderInitiation.yaml | 2/12 | 0.22 | 0.75 | 0.09 | 0.25 | 0.36 | Nula |

Con los otros pesos, PaymentOrderInitiation.yaml queda en 0.45 Baja, 0.27 Nula.

Pares de PaymentOrderInitiation.yaml:

- `POST /payments` → `Initiate` (E 0.52, S léxico 0.19, S MiniLM 0.74)
- `GET /payments/{PaymentId}` → `Retrieve` (E 0.54, S léxico 0.25, S MiniLM 0.76)

## `emiratos-nebras/v2.1-errata3/uae-insurance-openapi.yaml`

UAE Insurance API v2.1-errata3. OpenAPI 3.0.0. 52 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `eslovaquia-vub/vub-psd2-api_1.3.12_2024-08-23.yaml`

NextGenPSD2 XS2A Framework 1.3.12_VUB_2024-08-23. OpenAPI 3.0.1. 27 operaciones. Dominios con al menos un par: 7.

Se informa InternalBankAccount.yaml: AlignmentScore 0.31, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| InternalBankAccount.yaml | 2/27 | 0.02 | 0.40 | 0.04 | 0.50 | 0.31 | Nula |
| InvestmentAccount.yaml | 2/27 | 0.05 | 0.36 | 0.04 | 0.40 | 0.27 | Nula |
| SavingsAccount.yaml | 2/27 | 0.05 | 0.44 | 0.04 | 0.20 | 0.23 | Nula |
| CurrentAccount.yaml | 2/27 | 0.05 | 0.43 | 0.04 | 0.20 | 0.23 | Nula |
| VirtualAccount.yaml | 2/27 | 0.08 | 0.36 | 0.04 | 0.22 | 0.21 | Nula |

Pares de InternalBankAccount.yaml:

- `GET /v1/accounts` → `Notify` (E 0.61, S léxico 0.02, S MiniLM 0.41)
- `GET /v1/accounts/{account-id}` → `Retrieve` (E 0.59, S léxico 0.03, S MiniLM 0.39)

## `francia-stet/StetPsd2Api_1.6.3.2.final_OAS2.yaml`

No se puntúa. Swagger 2: los modelos están en definitions y el parser no los lee.

## `francia-stet/stetpsd2api-1.6.3.2.final-oas3.json`

PSD2 ASPSP services for AISP, PISP and CBPII. 1.6.3.2. OpenAPI 3.0.1. 15 operaciones. Dominios con al menos un par: 8.

Se informa VirtualAccount.yaml: AlignmentScore 0.21, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| VirtualAccount.yaml | 1/15 | 0.03 | 0.48 | 0.04 | 0.11 | 0.21 | Nula |
| InvestmentAccount.yaml | 1/15 | 0.03 | 0.48 | 0.04 | 0.20 | 0.24 | Nula |
| CurrentAccount.yaml | 1/15 | 0.02 | 0.50 | 0.04 | 0.10 | 0.21 | Nula |
| SavingsAccount.yaml | 1/15 | 0.02 | 0.49 | 0.04 | 0.10 | 0.21 | Nula |
| RewardPointsAccount.yaml | 1/15 | 0.02 | 0.42 | 0.04 | 0.33 | 0.26 | Nula |

El score más alto de la tabla es RewardPointsAccount.yaml (0.26). No se informa: su E es menor.

Pares de VirtualAccount.yaml:

- `GET /accounts` → `Retrieve` (E 0.57, S léxico 0.03, S MiniLM 0.48)

## `india-rebit/AA_2_1_0.yaml`

No se puntúa. Swagger 2: los modelos están en definitions y el parser no los lee.

## `manifiesto.json`

No se puntúa. Sin operaciones: no entra al score.

## `mexico-cnbv/atm_open_data_specification-1.0.0.json`

Open data ATM API specification 1.0.0. OpenAPI 2.0. 2 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `nueva-zelanda/cuentas/account-info-nz-openapi.yaml`

Account and Transaction API Specification v3.0.3. OpenAPI 3.0.3. 26 operaciones. Dominios con al menos un par: 16.

Se informa VirtualAccount.yaml: AlignmentScore 0.33, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| VirtualAccount.yaml | 5/26 | 0.16 | 0.43 | 0.10 | 0.44 | 0.33 | Nula |
| CurrentAccount.yaml | 3/26 | 0.11 | 0.63 | 0.06 | 0.30 | 0.33 | Nula |
| SavingsAccount.yaml | 3/26 | 0.11 | 0.62 | 0.06 | 0.30 | 0.33 | Nula |
| CorporateCurrentAccount.yaml | 3/26 | 0.11 | 0.62 | 0.06 | 0.30 | 0.33 | Nula |
| DirectDebit.yaml | 2/26 | 0.18 | 0.46 | 0.05 | 0.67 | 0.39 | Nula |

El score más alto de la tabla es DirectDebit.yaml (0.39). No se informa: su E es menor.

Pares de VirtualAccount.yaml:

- `GET /accounts` → `Retrieve` (E 0.57, S léxico 0.23, S MiniLM 0.43)
- `GET /accounts/{AccountId}` → `RetrieveCharge` (E 0.54, S léxico 0.00, S MiniLM 0.32)
- `GET /accounts/{AccountId}/direct-debits` → `RetrieveDirectDebit` (E 0.65, S léxico 0.29, S MiniLM 0.71)
- `GET /accounts/{AccountId}/scheduled-payments` → `RetrievePayment` (E 0.57, S léxico 0.00, S MiniLM 0.22)
- `GET /direct-debits` → `CaptureDirectDebit` (E 0.23, S léxico 0.29, S MiniLM 0.49)

## `nueva-zelanda/pagos/payment-initiation-nz-openapi.yaml`

Payment Initiation API Specification v3.0.3. OpenAPI 3.0.3. 8 operaciones. Dominios con al menos un par: 8.

Empatan CurrentAccount.yaml, SavingsAccount.yaml: AlignmentScore 0.26, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| CurrentAccount.yaml | 1/8 | 0.07 | 0.59 | 0.08 | 0.10 | 0.26 | Nula |
| SavingsAccount.yaml | 1/8 | 0.07 | 0.59 | 0.08 | 0.10 | 0.26 | Nula |
| VirtualAccount.yaml | 1/8 | 0.00 | 0.12 | 0.08 | 0.11 | 0.10 | Nula |
| InvestmentAccount.yaml | 1/8 | 0.08 | 0.46 | 0.08 | 0.20 | 0.24 | Nula |
| InternalBankAccount.yaml | 1/8 | 0.13 | 0.56 | 0.07 | 0.50 | 0.38 | Nula |

El score más alto de la tabla es InternalBankAccount.yaml (0.38). No se informa: su E es menor.

Pares de CurrentAccount.yaml:

- `GET /domestic-payments/{DomesticPaymentId}/debtor-account` → `RetrievePayment` (E 0.61, S léxico 0.07, S MiniLM 0.59)

Pares de SavingsAccount.yaml:

- `GET /domestic-payments/{DomesticPaymentId}/debtor-account` → `RetrievePayment` (E 0.61, S léxico 0.07, S MiniLM 0.59)

## `open-finance-brasil/OFB_accounts_2.4.2.yml`

API Accounts - Open Finance Brasil 2.4.2. OpenAPI 3.0.0. 6 operaciones. Dominios con al menos un par: 7.

Se informa CurrentAccount.yaml: AlignmentScore 0.40, nivel Baja.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| CurrentAccount.yaml | 3/6 | 0.02 | 0.61 | 0.30 | 0.30 | 0.40 | Baja |
| CorporateCurrentAccount.yaml | 3/6 | 0.02 | 0.61 | 0.28 | 0.30 | 0.40 | Nula |
| InvestmentAccount.yaml | 2/6 | 0.01 | 0.58 | 0.19 | 0.40 | 0.39 | Nula |
| SavingsAccount.yaml | 2/6 | 0.01 | 0.64 | 0.19 | 0.20 | 0.34 | Nula |
| VirtualAccount.yaml | 2/6 | 0.02 | 0.36 | 0.19 | 0.22 | 0.26 | Nula |

Con los otros pesos, CurrentAccount.yaml queda en 0.45 Baja, 0.36 Nula.

Pares de CurrentAccount.yaml:

- `GET /accounts` → `RetrieveDeposit` (E 0.56, S léxico 0.00, S MiniLM 0.63)
- `GET /accounts/{accountId}` → `RetrieveCharge` (E 0.55, S léxico 0.03, S MiniLM 0.70)
- `GET /accounts/{accountId}/transactions-current` → `Retrieve` (E 0.67, S léxico 0.02, S MiniLM 0.49)

## `open-finance-brasil/OFB_acquiring-services_1.0.1.yml`

API Acquiring Services - Open Finance Brasil 1.0.1. OpenAPI 3.0.0. 2 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `open-finance-brasil/OFB_admin_2.0.1.yml`

APIs Admin do Open Finance Brasil 2.0.1. OpenAPI 3.0.0. 1 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `open-finance-brasil/OFB_automatic-payments_2.0.0.yml`

API Automatic Payments - Open Finance Brasil 2.0.0. OpenAPI 3.0.0. 7 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `open-finance-brasil/OFB_bank-fixed-incomes_1.1.0.yml`

API Bank Fixed Incomes - Open Finance Brasil 1.1.0. OpenAPI 3.0.0. 5 operaciones. Dominios con al menos un par: 1.

Se informa ConsumerInvestments.yaml: AlignmentScore 0.33, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| ConsumerInvestments.yaml | 2/5 | 0.00 | 0.38 | 0.21 | 0.40 | 0.33 | Nula |

Pares de ConsumerInvestments.yaml:

- `GET /investments` → `RetrieveQuote` (E 0.50, S léxico 0.00, S MiniLM 0.35)
- `GET /investments/{investmentId}` → `Retrieve` (E 0.53, S léxico 0.00, S MiniLM 0.42)

## `open-finance-brasil/OFB_capitalization-bonds_2.0.0.yml`

API Capitalization-bonds - Open Finance Brasil 2.0.0. OpenAPI 3.0.0. 1 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `open-finance-brasil/OFB_channels_3.0.0.yml`

APIs OpenData do Open Finance Brasil 3.0.0. OpenAPI 3.0.0. 5 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `open-finance-brasil/OFB_common_2.0.1.yml`

APIs OpenData do Open Finance Brasil 2.0.1. OpenAPI 3.0.0. 2 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `open-finance-brasil/OFB_consents_3.3.1.yml`

API Consents - Open Finance Brasil 3.3.1. OpenAPI 3.0.0. 5 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `open-finance-brasil/OFB_credit-cards_2.3.1.yml`

API Credit-cards-accounts - Open Finance Brasil 2.3.1. OpenAPI 3.0.0. 7 operaciones. Dominios con al menos un par: 9.

Se informa CreditCard.yaml: AlignmentScore 0.54, nivel Baja.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| CreditCard.yaml | 5/7 | 0.04 | 0.65 | 0.33 | 0.62 | 0.54 | Baja |
| CurrentAccount.yaml | 3/7 | 0.01 | 0.58 | 0.23 | 0.30 | 0.37 | Nula |
| InvestmentAccount.yaml | 2/7 | 0.00 | 0.41 | 0.16 | 0.40 | 0.32 | Nula |
| SavingsAccount.yaml | 2/7 | 0.00 | 0.52 | 0.16 | 0.20 | 0.29 | Nula |
| CorporateCurrentAccount.yaml | 2/7 | 0.00 | 0.51 | 0.15 | 0.20 | 0.29 | Nula |

Pares de CreditCard.yaml:

- `GET /accounts` → `RetrieveRepayment` (E 0.44, S léxico 0.00, S MiniLM 0.71)
- `GET /accounts/{creditCardAccountId}` → `RetrieveInterest` (E 0.44, S léxico 0.03, S MiniLM 0.65)
- `GET /accounts/{creditCardAccountId}/bills` → `RetrieveBilling` (E 0.47, S léxico 0.06, S MiniLM 0.71)
- `GET /accounts/{creditCardAccountId}/limits` → `Retrieve` (E 0.51, S léxico 0.11, S MiniLM 0.62)
- `GET /accounts/{creditCardAccountId}/transactions` → `RetrieveCharge` (E 0.48, S léxico 0.02, S MiniLM 0.58)

## `open-finance-brasil/OFB_credit-fixed-incomes_1.1.0.yml`

API Credit Fixed Incomes - Open Finance Brasil 1.1.0. OpenAPI 3.0.0. 5 operaciones. Dominios con al menos un par: 1.

Se informa ConsumerInvestments.yaml: AlignmentScore 0.32, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| ConsumerInvestments.yaml | 2/5 | 0.00 | 0.34 | 0.21 | 0.40 | 0.32 | Nula |

Pares de ConsumerInvestments.yaml:

- `GET /investments` → `RetrieveQuote` (E 0.50, S léxico 0.00, S MiniLM 0.28)
- `GET /investments/{investmentId}` → `Retrieve` (E 0.53, S léxico 0.00, S MiniLM 0.41)

## `open-finance-brasil/OFB_credit-portability_1.0.0.yml`

API Credit Portability - Open Finance Brasil 1.0.0. OpenAPI 3.0.0. 6 operaciones. Dominios con al menos un par: 1.

Se informa CustomerProductAndServiceEligibility.yaml: AlignmentScore 0.27, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| CustomerProductAndServiceEligibility.yaml | 1/6 | 0.00 | 0.36 | 0.10 | 0.33 | 0.27 | Nula |

Pares de CustomerProductAndServiceEligibility.yaml:

- `GET /credit-operations/{contractId}/portability-eligibility` → `Retrieve` (E 0.59, S léxico 0.00, S MiniLM 0.36)

## `open-finance-brasil/OFB_customers_2.2.1.yml`

API Customers - Open Finance Brasil 2.2.1. OpenAPI 3.0.0. 6 operaciones. Dominios con al menos un par: 1.

Se informa MerchantRelations.yaml: AlignmentScore 0.27, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| MerchantRelations.yaml | 2/6 | 0.00 | 0.37 | 0.20 | 0.25 | 0.27 | Nula |

Pares de MerchantRelations.yaml:

- `GET /personal/financial-relations` → `Notify` (E 0.61, S léxico 0.00, S MiniLM 0.29)
- `GET /business/financial-relations` → `Retrieve` (E 0.62, S léxico 0.00, S MiniLM 0.45)

## `open-finance-brasil/OFB_enrollments_2.1.0.yml`

API Enrollments for Payment Initiation - Open Finance Brasil 2.1.0. OpenAPI 3.0.0. 8 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `open-finance-brasil/OFB_exchange_1.0.1.yml`

API Exchange - Open Finance Brasil 1.0.1. OpenAPI 3.0.0. 2 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `open-finance-brasil/OFB_exchanges_1.0.0.yml`

API Exchanges - Open Finance Brasil 1.0.0. OpenAPI 3.0.0. 3 operaciones. Dominios con al menos un par: 13.

Se informa eBranchOperations.yaml: AlignmentScore 0.43, nivel Baja.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| eBranchOperations.yaml | 2/3 | 0.00 | 0.32 | 0.30 | 0.67 | 0.43 | Baja |
| InformationProviderOperation.yaml | 2/3 | 0.00 | 0.38 | 0.30 | 1.00 | 0.56 | Baja |
| TraderPositionOperations.yaml | 2/3 | 0.00 | 0.36 | 0.30 | 0.17 | 0.27 | Nula |
| BranchLocationOperations.yaml | 2/3 | 0.00 | 0.19 | 0.29 | 0.50 | 0.33 | Nula |
| ATMNetworkOperations.yaml | 2/3 | 0.00 | 0.39 | 0.29 | 0.33 | 0.34 | Nula |

El score más alto de la tabla es InformationProviderOperation.yaml (0.56). No se informa: su E es menor.

Con los otros pesos, eBranchOperations.yaml queda en 0.38 Nula, 0.41 Baja.

Pares de eBranchOperations.yaml:

- `GET /operations` → `Retrieve` (E 0.44, S léxico 0.00, S MiniLM 0.33)
- `GET /operations/{operationId}` → `RetrieveInbound` (E 0.44, S léxico 0.00, S MiniLM 0.31)

## `open-finance-brasil/OFB_financings_2.4.0.yml`

API Financings - Open Finance Brasil 2.4.0. OpenAPI 3.0.0. 5 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `open-finance-brasil/OFB_funds_1.1.0.yml`

API Funds - Open Finance Brasil 1.1.0. OpenAPI 3.0.0. 5 operaciones. Dominios con al menos un par: 1.

Se informa ConsumerInvestments.yaml: AlignmentScore 0.31, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| ConsumerInvestments.yaml | 2/5 | 0.00 | 0.31 | 0.21 | 0.40 | 0.31 | Nula |

Pares de ConsumerInvestments.yaml:

- `GET /investments` → `Retrieve` (E 0.53, S léxico 0.00, S MiniLM 0.38)
- `GET /investments/{investmentId}` → `RetrieveQuote` (E 0.51, S léxico 0.00, S MiniLM 0.24)

## `open-finance-brasil/OFB_insurances_2.0.0.yml`

API Seguros - Open Finance Brasil 2.0.0. OpenAPI 3.0.0. 1 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `open-finance-brasil/OFB_investments_1.0.1.yml`

API Investments - Open Finance Brasil 1.0.1. OpenAPI 3.0.0. 5 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `open-finance-brasil/OFB_invoice-financings_2.4.0.yml`

API Invoice-financings - Open Finance Brasil 2.4.0. OpenAPI 3.0.0. 5 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `open-finance-brasil/OFB_loans_2.5.0.yml`

API Loans - Open Finance Brasil 2.5.0. OpenAPI 3.0.0. 5 operaciones. Dominios con al menos un par: 2.

Empatan MerchandisingLoan.yaml, MortgageLoan.yaml: AlignmentScore 0.23, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| MerchandisingLoan.yaml | 1/5 | 0.00 | 0.51 | 0.11 | 0.08 | 0.23 | Nula |
| MortgageLoan.yaml | 1/5 | 0.00 | 0.51 | 0.11 | 0.08 | 0.23 | Nula |

Pares de MerchandisingLoan.yaml:

- `GET /contracts/{contractId}/payments` → `RetrievePayment` (E 0.54, S léxico 0.00, S MiniLM 0.51)

Pares de MortgageLoan.yaml:

- `GET /contracts/{contractId}/payments` → `RetrievePayment` (E 0.54, S léxico 0.00, S MiniLM 0.51)

## `open-finance-brasil/OFB_opendata-accounts_1.0.1.yml`

API OpenData Accounts do Open Finance Brasil 1.0.1. OpenAPI 3.0.0. 2 operaciones. Dominios con al menos un par: 7.

Se informa CurrentAccount.yaml: AlignmentScore 0.45, nivel Baja.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| CurrentAccount.yaml | 2/2 | 0.00 | 0.59 | 0.55 | 0.20 | 0.45 | Baja |
| SavingsAccount.yaml | 2/2 | 0.00 | 0.59 | 0.55 | 0.20 | 0.45 | Baja |
| InvestmentAccount.yaml | 2/2 | 0.00 | 0.45 | 0.55 | 0.40 | 0.47 | Baja |
| InternalBankAccount.yaml | 2/2 | 0.00 | 0.35 | 0.55 | 0.50 | 0.47 | Baja |
| VirtualAccount.yaml | 2/2 | 0.00 | 0.41 | 0.55 | 0.22 | 0.40 | Nula |

El score más alto de la tabla es InvestmentAccount.yaml (0.47). No se informa: su E es menor.

Pares de CurrentAccount.yaml:

- `GET /personal-accounts` → `Retrieve` (E 0.56, S léxico 0.00, S MiniLM 0.60)
- `GET /business-accounts` → `RetrieveCharge` (E 0.54, S léxico 0.00, S MiniLM 0.58)

## `open-finance-brasil/OFB_opendata-creditcards_1.0.1.yml`

API OpenData Credit Cards do Open Finance Brasil 1.0.1. OpenAPI 3.0.0. 2 operaciones. Dominios con al menos un par: 1.

Se informa CreditCard.yaml: AlignmentScore 0.48, nivel Baja.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| CreditCard.yaml | 2/2 | 0.00 | 0.59 | 0.61 | 0.25 | 0.48 | Baja |

Pares de CreditCard.yaml:

- `GET /personal-credit-cards` → `Retrieve` (E 0.62, S léxico 0.00, S MiniLM 0.67)
- `GET /business-credit-cards` → `RetrieveCharge` (E 0.60, S léxico 0.00, S MiniLM 0.51)

## `open-finance-brasil/OFB_opendata-financings_1.0.1.yml`

API OpenData Financings do Open Finance Brasil 1.0.1. OpenAPI 3.0.0. 2 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `open-finance-brasil/OFB_opendata-invoicefinancings_1.0.1.yml`

API OpenData Invoice Financings do Open Finance Brasil 1.0.1. OpenAPI 3.0.0. 2 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `open-finance-brasil/OFB_opendata-loans_1.0.1.yml`

API OpenData Loans do Open Finance Brasil 1.0.1. OpenAPI 3.0.0. 2 operaciones. Dominios con al menos un par: 6.

Se informa Loan.yaml: AlignmentScore 0.51, nivel Baja.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| Loan.yaml | 2/2 | 0.00 | 0.71 | 0.57 | 0.25 | 0.51 | Baja |
| CorporateLoan.yaml | 2/2 | 0.00 | 0.65 | 0.55 | 0.18 | 0.46 | Baja |
| ConsumerLoan.yaml | 2/2 | 0.00 | 0.72 | 0.55 | 0.18 | 0.48 | Baja |
| MortgageLoan.yaml | 2/2 | 0.00 | 0.54 | 0.55 | 0.15 | 0.41 | Baja |
| MerchandisingLoan.yaml | 2/2 | 0.00 | 0.52 | 0.55 | 0.15 | 0.41 | Baja |

Pares de Loan.yaml:

- `GET /personal-loans` → `Retrieve` (E 0.58, S léxico 0.00, S MiniLM 0.68)
- `GET /business-loans` → `RetrieveCharge` (E 0.56, S léxico 0.00, S MiniLM 0.75)

## `open-finance-brasil/OFB_opendata-unarranged_1.0.1.yml`

API OpenData Unarranged Account Overdraft do Open Finance Brasil​ 1.0.1. OpenAPI 3.0.0. 2 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `open-finance-brasil/OFB_participants_1.0.0.yml`

Participantes Open Finance Brasil 1.0.0. OpenAPI 3.0.0. 1 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `open-finance-brasil/OFB_payments_4.0.0.yml`

API Payment Initiation - Open Finance Brasil 4.0.0. OpenAPI 3.0.0. 6 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `open-finance-brasil/OFB_payroll-credit-portability_1.0.0-beta.1.yml`

API Payroll Credit Portability - Open Finance Brasil 1.0.0-beta.1. OpenAPI 3.0.0. 8 operaciones. Dominios con al menos un par: 1.

Se informa CustomerProductAndServiceEligibility.yaml: AlignmentScore 0.26, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| CustomerProductAndServiceEligibility.yaml | 1/8 | 0.00 | 0.36 | 0.07 | 0.33 | 0.26 | Nula |

Pares de CustomerProductAndServiceEligibility.yaml:

- `GET /credit-operations/{contractId}/portability-eligibility` → `Retrieve` (E 0.59, S léxico 0.00, S MiniLM 0.36)

## `open-finance-brasil/OFB_pension_2.0.0.yml`

API Pension - Open Finance Brasil 2.0.0. OpenAPI 3.0.0. 2 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `open-finance-brasil/OFB_products-services_3.0.0.yml`

API's OpenData do Open Finance Brasil 3.0.0. OpenAPI 3.0.0. 12 operaciones. Dominios con al menos un par: 14.

Se informa CreditCard.yaml: AlignmentScore 0.31, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| CreditCard.yaml | 2/12 | 0.00 | 0.59 | 0.10 | 0.25 | 0.31 | Nula |
| Loan.yaml | 2/12 | 0.00 | 0.71 | 0.10 | 0.25 | 0.35 | Nula |
| InvestmentAccount.yaml | 2/12 | 0.00 | 0.45 | 0.09 | 0.40 | 0.31 | Nula |
| CurrentAccount.yaml | 2/12 | 0.00 | 0.59 | 0.09 | 0.20 | 0.29 | Nula |
| SavingsAccount.yaml | 2/12 | 0.00 | 0.59 | 0.09 | 0.20 | 0.29 | Nula |

El score más alto de la tabla es Loan.yaml (0.35). No se informa: su E es menor.

Pares de CreditCard.yaml:

- `GET /personal-credit-cards` → `Retrieve` (E 0.62, S léxico 0.00, S MiniLM 0.67)
- `GET /business-credit-cards` → `RetrieveCharge` (E 0.60, S léxico 0.00, S MiniLM 0.51)

## `open-finance-brasil/OFB_resources_3.1.0.yml`

API Resources - Open Finance Brasil 3.1.0. OpenAPI 3.0.0. 1 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `open-finance-brasil/OFB_treasure-titles_1.1.0.yml`

API Treasure Titles - Open Finance Brasil 1.1.0. OpenAPI 3.0.0. 5 operaciones. Dominios con al menos un par: 1.

Se informa ConsumerInvestments.yaml: AlignmentScore 0.34, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| ConsumerInvestments.yaml | 2/5 | 0.00 | 0.40 | 0.21 | 0.40 | 0.34 | Nula |

Pares de ConsumerInvestments.yaml:

- `GET /investments` → `Retrieve` (E 0.53, S léxico 0.00, S MiniLM 0.49)
- `GET /investments/{investmentId}` → `RetrieveQuote` (E 0.51, S léxico 0.00, S MiniLM 0.31)

## `open-finance-brasil/OFB_unarranged-accounts-overdraft_2.5.0.yml`

API Unarranged-accounts-overdraft - Open Finance Brasil 2.5.0. OpenAPI 3.0.0. 5 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `open-finance-brasil/OFB_variable-incomes_1.3.0.yml`

API Variable Incomes - Open Finance Brasil 1.3.0. OpenAPI 3.0.0. 6 operaciones. Dominios con al menos un par: 1.

Se informa ConsumerInvestments.yaml: AlignmentScore 0.28, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| ConsumerInvestments.yaml | 2/6 | 0.00 | 0.25 | 0.17 | 0.40 | 0.28 | Nula |

Pares de ConsumerInvestments.yaml:

- `GET /investments` → `Retrieve` (E 0.53, S léxico 0.00, S MiniLM 0.35)
- `GET /investments/{investmentId}` → `RetrieveQuote` (E 0.51, S léxico 0.00, S MiniLM 0.15)

## `open-finance-brasil/OFB_webhook_1.2.0.yml`

API Webhook - Open Finance Brasil 1.2.0. OpenAPI 3.0.0. 5 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `polonia-polishapi/PolishAPI-CallBack-ver3_0.yaml`

No se puntúa. Swagger 2: los modelos están en definitions y el parser no los lee.

## `polonia-polishapi/PolishAPI-ver3_0.yaml`

No se puntúa. Swagger 2: los modelos están en definitions y el parser no los lee.

## `polonia-polishapi/Zmiany_PolishAPI-ver3_0_1.yaml`

No se puntúa. Swagger 2: los modelos están en definitions y el parser no los lee.

## `reino-unido/account-info-openapi.yaml`

Account and Transaction API Specification 4.0.1. OpenAPI 3.0.0. 29 operaciones. Dominios con al menos un par: 17.

Se informa VirtualAccount.yaml: AlignmentScore 0.33, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| VirtualAccount.yaml | 5/29 | 0.14 | 0.46 | 0.09 | 0.44 | 0.33 | Nula |
| CurrentAccount.yaml | 3/29 | 0.17 | 0.62 | 0.06 | 0.30 | 0.33 | Nula |
| SavingsAccount.yaml | 3/29 | 0.17 | 0.61 | 0.06 | 0.30 | 0.32 | Nula |
| CorporateCurrentAccount.yaml | 3/29 | 0.17 | 0.61 | 0.06 | 0.30 | 0.32 | Nula |
| DirectDebit.yaml | 2/29 | 0.10 | 0.43 | 0.05 | 0.67 | 0.38 | Nula |

El score más alto de la tabla es DirectDebit.yaml (0.38). No se informa: su E es menor.

Pares de VirtualAccount.yaml:

- `GET /accounts` → `Retrieve` (E 0.59, S léxico 0.16, S MiniLM 0.48)
- `GET /accounts/{AccountId}` → `RetrieveCharge` (E 0.57, S léxico 0.10, S MiniLM 0.36)
- `GET /accounts/{AccountId}/direct-debits` → `RetrieveDirectDebit` (E 0.68, S léxico 0.26, S MiniLM 0.70)
- `GET /accounts/{AccountId}/scheduled-payments` → `RetrievePayment` (E 0.60, S léxico 0.00, S MiniLM 0.23)
- `GET /direct-debits` → `CaptureDirectDebit` (E 0.26, S léxico 0.20, S MiniLM 0.51)

## `reino-unido/confirmation-funds-openapi.yaml`

Confirmation of Funds API Specification 4.0.1. OpenAPI 3.0.0. 4 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `reino-unido/event-notifications-openapi.yaml`

Event Notification API Specification - TPP Endpoints 4.0.1. OpenAPI 3.0.0. 1 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.

## `reino-unido/events-openapi.yaml`

Events API Specification - ASPSP Endpoints 4.0.1. OpenAPI 3.0.0. 5 operaciones. Dominios con al menos un par: 1.

Se informa PromotionalEvents.yaml: AlignmentScore 0.28, nivel Nula.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| PromotionalEvents.yaml | 1/5 | 0.20 | 0.47 | 0.11 | 0.25 | 0.28 | Nula |

Pares de PromotionalEvents.yaml:

- `POST /events` → `Create` (E 0.57, S léxico 0.20, S MiniLM 0.47)

## `reino-unido/payment-initiation-openapi.yaml`

Payment Initiation API 4.0.1. OpenAPI 3.0.0. 41 operaciones. Dominios con al menos un par: 4.

Se informa StandingOrder.yaml: AlignmentScore 0.56, nivel Baja.

| Dominio | Pares | S léxico | S MiniLM | E | C | Score | Nivel |
|---|---|---|---|---|---|---|---|
| StandingOrder.yaml | 10/41 | 0.20 | 0.58 | 0.11 | 1.00 | 0.56 | Baja |
| ProcessingOrder.yaml | 4/41 | 0.10 | 0.46 | 0.05 | 1.00 | 0.50 | Baja |
| MarketOrder.yaml | 4/41 | 0.10 | 0.43 | 0.05 | 0.40 | 0.29 | Nula |
| ServicingOrder.yaml | 4/41 | 0.13 | 0.46 | 0.04 | 1.00 | 0.50 | Baja |

Pares de StandingOrder.yaml:

- `POST /domestic-standing-order-consents` → `Initiate` (E 0.53, S léxico 0.14, S MiniLM 0.48)
- `GET /domestic-standing-order-consents/{ConsentId}` → `Retrieve` (E 0.55, S léxico 0.17, S MiniLM 0.45)
- `POST /domestic-standing-orders` → `InitiateStandingOrderPayment` (E 0.58, S léxico 0.19, S MiniLM 0.59)
- `GET /domestic-standing-orders/{DomesticStandingOrderId}` → `Control` (E 0.39, S léxico 0.34, S MiniLM 0.56)
- `GET /domestic-standing-orders/{DomesticStandingOrderId}/payment-details` → `RetrieveStandingOrderPayment` (E 0.61, S léxico 0.31, S MiniLM 0.78)
- `POST /international-standing-order-consents` → `Exchange` (E 0.36, S léxico 0.10, S MiniLM 0.54)
- `GET /international-standing-order-consents/{ConsentId}` → `Execute` (E 0.28, S léxico 0.14, S MiniLM 0.56)
- `POST /international-standing-orders` → `Request` (E 0.46, S léxico 0.11, S MiniLM 0.55)
- `GET /international-standing-orders/{InternationalStandingOrderPaymentId}` → `ExchangeStandingOrderPayment` (E 0.38, S léxico 0.22, S MiniLM 0.62)
- `GET /international-standing-orders/{InternationalStandingOrderPaymentId}/payment-details` → `UpdateStandingOrderPayment` (E 0.34, S léxico 0.31, S MiniLM 0.69)

## `reino-unido/vrp-openapi.yaml`

OBL VRP Profile 4.0.1. OpenAPI 3.0.0. 9 operaciones. Dominios con al menos un par: 0.

Ningún Service Domain abrió un par. AlignmentScore 0, nivel Nula.
