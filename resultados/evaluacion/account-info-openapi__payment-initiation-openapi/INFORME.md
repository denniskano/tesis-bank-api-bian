# Alineación con BIAN v14

Fecha: 2026-12-03T04:36:30Z

Referencia: commit `b58bf4c2c300dd018afc084e9bb24b7adaaa3500`, 242 Service Domains con operaciones firmadas, 16 YAML sin operaciones fuera del score.

Cada archivo se firma con el parser de la tesis. Si firma, se calcula S, E, C y AlignmentScore = (S+E+C)/3 contra cada Service Domain de la referencia que tiene operaciones y que el parser firmó. Se informa el de mayor E. Si empatan E y AlignmentScore, se informan los dos. Los niveles (Alta 0,80, Media 0,60, Baja 0,40; por debajo, Nula) siguen siendo convención. No hay etiquetas, ni F1, ni kappa. Varios archivos no se promedian.

E usa los pesos del protocolo 2: 0,25 recurso, 0,10 acción, 0,20 ruta, 0,15 verbo, 0,15 profundidad y 0,15 esquema. Esos pesos no salen de etiquetas. La puerta de ruta mira la cabeza del dominio, no todos los tokens del nombre compuesto. S léxico es Jaccard y TF-IDF. S MiniLM puntúa los mismos pares y no abre otros. C es la fracción de tags CR - y BQ - del dominio que recibió al menos un par.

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
