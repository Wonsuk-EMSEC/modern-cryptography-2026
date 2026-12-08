# Part07: Web of Trust

**한국어** | [English](../../../en/labs/lab05/part07/README.md)

[Lab05 공통 안내](../README.md) · [제출 보고서](../REPORT_TEMPLATE.md)

## 강의자료와의 연결

[#6_Crypto Application_Email Encryption.pdf](../%236_Crypto%20Application_Email%20Encryption.pdf)의 **실제 PDF 페이지**를 기준으로 합니다.
인쇄된 슬라이드 번호와 구분하세요. 관련 장표 제목은 다음과 같습니다.

- 26페이지: **Public Key Authentication in Hierarchical PKI**
- 27페이지: **Web of Trust**
- 28페이지: **Web of Trust**
- 29페이지: **Ownertrust vs. Key Validity**
- 30페이지: **Key Validity Calculation**
- 31페이지: **Web of Trust Example**

## 준비와 수정할 파일

선행 구현: [Part01](../part01/README.md) · [Part02](../part02/README.md). 앞선 함수는 이 Part에서도 재사용합니다.

- [학생 코드: starter/trust.py](starter/trust.py)
- [검사 코드: tests/check.py](tests/check.py)
- [공통 GnuPG 도구](../common.py)와 [합성 입력](../data/)

모든 명령은 공통 안내의 환경 준비를 마친 **course 컨테이너의 `/workspace`**에서 실행합니다.
RSA 3072비트·AES-256·SHA-256의 호환성 설정과 공통 안내의 실습 범위를 따르세요.
제공된 실행 중 생성 자료만 사용하며 개인키·비밀번호·원시 세션 키를 저장소,
공유 폴더, 로그나 보고서에 남기지 않습니다.

## 실행과 검사

```console
cd /workspace
python3 -m labs.lab05.part07.tests.check
```

`python3 -m labs.lab05.check --part 7` 또는
`make -C labs/lab05 grade PART=7`로도 같은 Part를 검사할 수 있습니다.
다른 작업 공간을 준비했다면 검사에 `--workspace`로 같은 경로를 전달하세요.
TODO가 남아 있으면 실패하는 것이 정상입니다. 출력에 안내되는 공개 산출물과
실패 사례를 관찰하고, 아래 Checkpoint Questions 전체에 답하세요.

## 배경

Key Validity는 키·UID 연결을 받아들일 근거이고, Ownertrust는 그 소유자를
**다른 키의 인증자**로 얼마나 신뢰할지에 대한 로컬 설정입니다. Unknown은
미설정·불확실 상태, Never는 명시적으로 인증자로 신뢰하지 않는 상태입니다.
Ownertrust 내보내기 값은 Unknown `2`, Never `3`, Marginal `4`, Full `5`로
구분하며, 이를 `--with-colons`의 Key Validity 코드와 혼동하지 마세요.

Alice 자신의 키를 Ultimate 출발점으로 사용합니다. 직접 확인한 키에는
`certify_key(..., local=True)`로 **Local Certification**을 만들고, Bob이
Charlie에게 부여해 전달할 인증은 기본 `local=False`의 **Exportable
Certification**으로 만듭니다. 화면의 지문 확인, 인증 서명, Ownertrust 설정은
서로 다른 동작입니다. [GnuPG 로컬·배포 가능 인증](https://www.gnupg.org/documentation/manuals/gnupg/OpenPGP-Key-Management.html)

이 실험의 정책은 `completes-needed=1`, `marginals-needed=3`,
`max-cert-depth=5`로 명시합니다. 깊이는 인증 경로 제한이며 신뢰가 자동으로
위임되는 횟수가 아닙니다. 일반 인증 서명은 인증자의 Ownertrust를 다른 키로
전파하지 않습니다. **OpenPGP Trust Signature에 의한 신뢰 위임은 범위에서
제외**합니다. [GnuPG 신뢰 문턱값](https://www.gnupg.org/documentation/manuals/gnupg/GPG-Configuration-Options.html)

```mermaid
flowchart LR
    subgraph view["Alice 키링에서 판단 · 실험 B"]
        alice["Alice<br/>자기 키: Ultimate"] -->|Bob 키를 로컬 인증| bob["Bob<br/>Validity: Full"]
        bob -->|Charlie 키를 배포 가능 인증| charlie["Charlie<br/>Validity: Bob의 Ownertrust에 따라 변화"]
        trust["Alice가 정하는 Bob의 Ownertrust<br/>Unknown · Never · Marginal · Full"] -.->|인증자로서 신뢰할 정도| bob
    end
```

실선은 키 인증, 점선은 Alice의 로컬 Ownertrust 설정입니다. Bob의 인증이 포함된
Charlie 공개키를 Alice가 가져온 뒤 평가하며, Ownertrust가 Charlie에게 전파되는 것은 아닙니다.

## 실습 내용

**목표:** 키 인증, Ownertrust, Key Validity를 실제 신뢰 데이터베이스에서
구분합니다. `certify_key`, `set_ownertrust`, `key_validity`를 구현하세요.
`--trust-model pgp`로 인증 관계를 평가하며 전체 신뢰 레이블을 고정 문자열로
출력하는 방식으로 대체하지 않습니다.

| Step | 수행할 실험 |
|---|---|
| 07-1 | Alice가 Bob과 Charlie의 공개키 Import |
| 07-2 | 초기 Key Validity와 Ownertrust 기록 |
| 07-3 | Alice가 Bob의 지문을 확인하고 Bob 공개키의 UID를 로컬 인증 |
| 07-4 | Bob이 Charlie의 지문을 확인하고 배포 가능한 UID 인증 생성 |
| 07-5 | Bob의 인증이 포함된 Charlie 공개키를 Alice에게 전달 |
| 07-6 | Alice가 Bob의 Ownertrust를 Unknown, Never, Marginal, Full로 각각 변경 |
| 07-7 | 신뢰 데이터베이스를 갱신해 Charlie의 Key Validity 변화 기록 |
| 07-8 | Lab04의 CA 기반 신뢰 모델과 비교 |

Ownertrust는 그 키의 소유자를 다른 키의 인증자로 얼마나 믿을지에 대한 로컬
설정이며 키 인증 서명과 별개입니다. 실험에서 적용한 완전·부분 신뢰 경로의
문턱값도 기록하세요. 인증자가 한 명인 상황에서 `Marginal`을 설정한 것만으로
완전한 유효성이 생긴다고 가정하지 마세요. 참고할 기능은 `--sign-key`,
`--list-sigs`, `--check-sigs`, `--edit-key`, `--check-trustdb`,
`--export-ownertrust`입니다.

| 비교 항목 | CA-based PKI | Web of Trust |
|---|---|---|
| 신뢰 구조 | 계층 구조 | 사용자별 분산 인증 관계 |
| 신뢰 기준 | 신뢰하는 Root CA | 자신과 신뢰하는 인증자 |
| 키 인증 | CA의 인증서 | 개별 사용자의 키 인증 서명 |
| 판단 | 인증 경로와 검증 정책 | 인증 경로, Ownertrust와 문턱값 |
| 관리 | CA와 Trust Store | 사용자별 키링과 신뢰 설정 |
| 폐기 | CRL·OCSP 등의 배포 | Revocation Signature 배포 |

### Experiment A — Direct Certification

독립된 Alice 키링에서 Bob의 전체 지문을 확인한 뒤 `local=True`로 Bob의 UID를
직접 인증하세요. Bob의 Ownertrust만 Unknown·Never·Marginal·Full로 바꾸어도
직접 인증한 Bob의 Validity가 Full로 유지되는지 관찰합니다. 일반 공개키 Export
후 새 검증자에게 Import하여 이 로컬 인증이 전달되지 않는지도 확인하세요.

### Experiment B — Indirect Key Validation

다른 경로가 없는 별도 키링에서 `Alice -> Bob -> Charlie` 인증 경로를 구성합니다.
화살표는 일반 Certification Signature입니다. Alice의 Bob 인증은 로컬 인증,
Bob의 Charlie 인증은 `local=False`의 배포 가능한 인증으로 만듭니다.
Alice는 Charlie를 직접 인증하지 않습니다. Bob 인증이 포함된 Charlie 공개키를
Alice에게 가져온 뒤 Bob의 Ownertrust만 바꾸세요.

| Bob Ownertrust | Bob Validity | Charlie의 예상 의미 |
|---|---|---|
| Unknown | Full | Insufficient validation |
| Never | Full | Insufficient validation |
| Marginal | Full | Marginal |
| Full | Full | Full |

### Experiment C — Three Marginal Introducers

이 실험에서만 필요한 추가 인증자 키를 생성합니다. Alice가 직접 확인·인증한
서로 다른 세 인증자가 **같은 Charlie 키와 UID**를 각각 인증하도록 하세요.
세 인증자의 Ownertrust를 모두 Marginal로 설정하고, 인증이 1개·2개·3개인
서로 격리된 조건을 비교합니다. 세 번째 유효 인증이 추가되었을 때
`marginals-needed=3`에 따라 Full Validity에 도달하는지 실제 trustdb로 확인합니다.
유효하지 않은 인증자·서명이나 다른 UID의 인증을 개수에 포함하지 마세요.

### Experiment D — Multi-depth Certification Chain

이 실험에서만 사용할 Dave 키를 생성하고 별도 키링에
`Alice -> Bob -> Charlie -> Dave` 경로를 구성합니다. Bob의 Ownertrust는 Full로
유지하고 다음 두 조건을 비교하세요. Alice가 Charlie나 Dave를 직접 인증하는
추가 경로는 만들지 않습니다.

| 조건 | Bob Ownertrust | Charlie Validity | Charlie Ownertrust | Dave의 예상 의미 |
|---|---|---|---|---|
| 1 | Full | Full | Unknown | Insufficient validation |
| 2 | Full | Full | Full | Full |

Charlie의 Validity가 Full이어도 인증자로서의 Ownertrust가 자동으로 Full이
되지 않는다는 점을 설명하세요. 각 조건은 유효한 키·인증 서명과 다른 신뢰
경로가 없다는 전제입니다. A–D는 독립 GNUPGHOME에서 실행하므로 앞선 실험의
Ownertrust나 인증을 재사용하지 않습니다.

`direct-certification.csv`, `indirect-validation.csv`,
`marginal-introducers.csv`, `multi-depth-chain.csv`와 통합 `trust-results.csv`의
**원시 Ownertrust/Validity 코드·의미·판정**을 함께 기록하세요. 직접 인증 A의
4개, 간접 B의 4개, Marginal C의 3개, 깊이 D의 2개로 총 13개 조건입니다.
확인 환경 GnuPG 2.4.4에서 B의 Charlie 원시 코드는 `q,q,m,f`, C는 `m,m,f`,
D의 Dave는 `q,f`로 관찰됩니다. `q`는 부족한 검증 상태의 표시이며 Never
Ownertrust 값 `3`과 같은 코드가 아닙니다. `--list-sigs`, `--check-sigs`,
`--export-ownertrust`, `--import-ownertrust`, `--check-trustdb`,
`--with-colons --list-keys`로 실제 기록을 대조하세요.

## 예상 관찰

A에서는 Bob의 Ownertrust 네 설정 모두에서 직접 인증된 Bob의 Validity가 Full입니다. B·C·D에서는 위 경로와 문턱값에 따른 의미를 실제 trustdb 출력과 비교합니다. `unknown`·`undefined` 등 표시와 의미를 구분해 원시 Validity 코드도 기록하며, 결과를 고정 문자열이나 모의 계산으로 대체하지 않습니다.

## Checkpoint Questions

1. Alice가 Bob을 직접 인증하는 것과 Bob의 Ownertrust를 Full로 설정하는 것은 어떻게 다른가요?
2. Unknown·Never·Marginal·Full에서 관찰한 Charlie의 유효성과 문턱값의 관계를 설명하세요.
3. Lab04와 이번 실습에서 누가 어떤 신뢰 기준을 설정하고 갱신하나요?
4. Unknown과 Never를 구별하고, 둘 모두에서 직접 인증한 Bob의 Validity가 Full일 수 있는 이유를 설명하세요.
5. Marginal 인증자가 1·2·3명일 때의 실제 원시 코드와 같은 UID를 인증해야 하는 조건을 설명하세요.
6. Charlie의 Validity와 Ownertrust가 서로 다를 수 있는 이유, Dave 경로에서 깊이 제한과 신뢰 위임의 차이를 설명하세요.

## 정리와 초기화

같은 Part 검사 명령을 다시 실행하면 새 관찰 경로를 사용합니다. 이전 산출물과
현재 실행의 산출물을 구별하고 원본 참여자 키링에 임의로 폐기·Ownertrust를
반영하지 마세요. 수동 실험에서 바꾼 신뢰 상태를 자동 검사에 재사용하지 않습니다.
키 만료·컨테이너 재생성 후에는 [공통 안내](../README.md)의 새 작업 공간 준비
절차를 따르세요. 개인키·비밀번호·원시 세션 키는 제출하지 않습니다.
