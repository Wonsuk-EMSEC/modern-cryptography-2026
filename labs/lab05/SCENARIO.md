# Lab05 시나리오

**한국어** | [English](../../en/labs/lab05/SCENARIO.md)

각 열은 역할별 처리 흐름이며, 자동 검사는 `course` 하나에서 독립 키링으로 실행합니다.

<a id="part01"></a>

## Part01 — 이 공개키가 정말 Bob의 것인가?

**공개키는 전달해도 되지만, 공개키에 적힌 이름만 믿어서는 안 됩니다.**
`setup`은 네 참여자의 키를 생성합니다. 그림은 Alice·Bob만 펼쳤습니다.
검사기는 공개키 전용 관찰 키링에서 교환을 검사하고, 별도의 Alice 키링에서 로컬 인증을 확인합니다.

```mermaid
sequenceDiagram
    autonumber
    participant A as Alice 콘솔
    participant B as Bob 콘솔
    participant V as 공개키 관찰 콘솔
    Note over A,B: 각자의 개인키는 각자의 비공개 키링에 보관
    A->>A: create_identity() — RSA 주키 SC와 암호화 서브키 E 생성
    B->>B: create_identity() — RSA 주키 SC와 암호화 서브키 E 생성
    A->>A: export_public_key() — Alice 공개키 내보내기
    B->>B: export_public_key() — Bob 공개키 내보내기
    A->>V: Alice 공개키 전달
    B->>V: Bob 공개키 전달
    V->>V: import_key() — 공개키 두 개 가져오기
    V->>V: primary_fingerprints() — 주키 지문만 두 개 확인
    V->>V: 개인키 없음 · RSA3072 · 주키 SC와 서브키 E 확인
    B->>A: Bob 공개키 전달
    Note over A,B: 별도 신뢰 경로의 Bob 전체 지문과 대조 — 파일에 적힌 지문만 믿지 않음
    A->>A: 일치한 Bob 키를 로컬 인증
    A->>A: Bob 키의 Validity가 Full인지 확인
```

<a id="part02"></a>

## Part02 — Bob만 읽게 하려면 어떤 키로 무엇을 암호화하는가?

전제: Alice가 Bob의 전체 지문을 확인하고 공개키를 로컬 인증했습니다.
**Alice가 암호화했어도 수신자에 Alice를 넣지 않으면 Alice의 개인키로 복호화할 수 없습니다.**

```mermaid
sequenceDiagram
    autonumber
    participant A as Alice 콘솔
    participant B as Bob 콘솔
    participant E as Eve 콘솔
    participant X as 빈 키링 콘솔
    A->>A: encrypt_file() — 원문을 무작위 세션 키 K로 AES 암호화
    A->>A: Bob 공개키로 K 보호 — PKESK 1개와 SEIPD 1개
    A->>B: 암호문 전달
    B->>B: decrypt_file() — Bob 개인 서브키로 K 복구
    B->>B: K로 복호화하고 MDC 확인 — 원본과 동일
    A->>A: 자기 개인키로 같은 암호문 복호화 — 실패
    A->>E: 같은 암호문 제공
    E->>E: Eve 개인키로 복호화 — 실패
    A->>A: 같은 원문을 다시 암호화 — 암호문과 K가 달라짐
    A->>A: Armor 생성 후 dearmor — 해당 Armor의 패킷 바이트 보존
    A->>X: 암호문만 제공
    X->>X: 외부 패킷만 관찰 — 내부 Literal Data는 보이지 않음
    B->>B: extract_session_key() — 첫 메시지의 K 추출
    Note over B,X: 검사기 메모리 안에서 K 전달 — 공유 폴더나 로그에 기록하지 않음
    B-->>X: 실험용 세션 키 K
    X->>X: decrypt_with_session_key() — 개인키 없이 원문 복구
    Note over A,B: 별도 변조 실험 — 검사기가 암호화 데이터의 바이트 변경
    B->>B: 변조 암호문 복호화 — 무결성 실패로 거부
```

<a id="part03"></a>

## Part03 — 수신자가 늘면 파일을 여러 번 암호화하는가?

아래는 수신자가 Alice·Bob·Charlie 세 명인 경우입니다.
검사는 파일 크기 3종 × 수신자 수 3종으로 총 9개 조건을 실행합니다.

```mermaid
sequenceDiagram
    autonumber
    participant A as Alice 콘솔
    participant B as Bob 콘솔
    participant C as Charlie 콘솔
    participant E as Eve 콘솔
    Note over A,C: 수신자 공개키와 신뢰 준비 완료
    A->>A: 파일을 하나의 K로 한 번 암호화 — SEIPD 1개
    A->>A: 같은 K를 Alice·Bob·Charlie 공개키로 각각 보호 — PKESK 3개
    A->>B: 하나의 다중 수신자 암호문 전달
    A->>C: 동일한 암호문 전달
    A->>A: Alice용 PKESK를 개인키로 풀어 K와 원문 복구
    B->>B: Bob용 PKESK를 개인키로 풀어 K와 원문 복구
    C->>C: Charlie용 PKESK를 개인키로 풀어 K와 원문 복구
    Note over A,C: 검사기가 K와 원문 일치를 비교 — K 값은 출력하지 않음
    A->>E: 동일한 암호문 제공
    E->>E: Eve용 PKESK 없음 — 복호화 실패
    A->>A: 수신자 1·2·3명과 파일 1 KiB·1 MiB·10 MiB로 반복
    A->>A: PKESK 수·SEIPD 수·암호문 크기를 CSV에 기록
```

<a id="part04"></a>

## Part04 — 유효한 서명이라는 사실만으로 Alice가 보냈다고 할 수 있는가?

Bob 열은 검사기의 공개키 전용 검증자 키링을 나타냅니다.
Alice·Eve 공개키는 있지만, 키를 가져온 것만으로 신원이 인증되지는 않습니다.

```mermaid
sequenceDiagram
    autonumber
    participant A as Alice 콘솔
    participant B as Bob 검증 콘솔
    participant E as Eve 콘솔
    A->>A: sign_detached() — Alice 개인 주키로 파일 서명
    A->>B: 원문과 분리 서명 전달 — 파일 내용은 숨겨지지 않음
    B->>B: verified_signer() — 서명 유효, Alice 주키 지문 반환
    Note over B: 신원 신뢰 미설정이어도 서명 계산은 유효할 수 있음
    B->>B: 원문만 바꿔 검증 — 실패
    B->>B: 원문을 유지하고 서명만 바꿔 검증 — 실패
    E->>E: 같은 원문을 Eve 개인 주키로 서명
    E->>B: 원문과 Eve 서명 전달
    B->>B: verified_signer() — 서명 유효, Eve 주키 지문 반환
    B->>B: verify_pinned() — 기대한 Alice 지문과 달라 거부
    Note over B: Alice 공개키가 없는 별도 키링으로 비교
    B->>B: Alice 서명 검증 — 공개키 부재로 검증 불가
```

<a id="part05"></a>

## Part05 — 암호화와 서명을 함께 하면 무엇을 각각 확인해야 하는가?

전제: 송신자는 Bob 키를 확인했고, Bob은 별도로 확인한 Alice 전체 지문을 기준으로 수락합니다.

```mermaid
sequenceDiagram
    autonumber
    participant A as Alice 콘솔
    participant B as Bob 콘솔
    participant E as Eve 콘솔
    A->>B: Bob 공개키로 암호화만 한 메시지
    E->>B: Eve도 Bob 공개키로 암호화한 메시지
    B->>B: 둘 다 복호화·MDC 성공 — Alice 발신 증거는 없음
    Note over A,E: 분리 서명만 한 경우도 비교 — 암호화와 MDC는 N/A
    A->>B: 원문과 Alice 분리 서명
    E->>B: 원문과 Eve 분리 서명
    B->>B: 둘 다 서명 유효 — Alice 지문과 일치하는 것은 Alice 서명뿐
    A->>A: sign_encrypt() — Alice 개인키로 서명 후 Bob에게 암호화
    A->>B: 인라인 서명이 들어 있는 암호문
    B->>B: decrypt_verify() — 복호화와 MDC 확인
    B->>B: 내부 서명 검증과 Alice 전체 지문 비교
    B->>B: 모두 성공 — 인증된 평문 저장
    E->>E: Eve 개인키로 서명 후 Bob에게 암호화
    E->>B: Alice가 보낸 것처럼 제시
    B->>B: 복호화·MDC·서명 계산 성공, Alice 지문 불일치
    B->>B: Alice 메시지로 거부 — 기존 출력 보존
```

<a id="part06"></a>

## Part06 — Bob의 공개키 대신 Eve의 키를 받으면 어떻게 되는가?

**Eve 키의 이름·이메일은 Bob과 같지만 전체 지문은 다릅니다.**
이 그림은 비교 실험을 이해 순서로 묶었습니다. 검사 코드는 지문 차단부터 확인합니다.

```mermaid
sequenceDiagram
    autonumber
    participant A as Alice 콘솔
    participant E as Eve 콘솔
    participant B as Bob 콘솔
    E->>A: Bob의 UID를 붙인 Eve 공개키 제공
    A->>A: 기본 신뢰 정책으로 암호화 시도 — 미확인 키라 거부
    Note over A,E: 이 공격 실험에서만 allow_untrusted=True로 경고 우회
    A->>E: Bob 키라고 오인한 Eve 키에 암호화
    E->>E: Eve 개인키로 복호화 — 원문 열람 성공
    Note over A,B: 이 최초 암호문은 진짜 Bob 개인키로 읽을 수 없음
    E->>E: 확인·로컬 인증한 진짜 Bob 공개키로 재암호화
    E->>B: 재암호화한 메시지 전달
    B->>B: 복호화 성공 — Eve가 읽었다는 사실은 이것만으로 알 수 없음
    Note over A,B: Alice 분리 서명이 있는 원문 중계와 비교
    A->>B: 원문에 대한 Alice 분리 서명 제공
    B->>B: 중계된 원문이 그대로면 Alice 서명 유효
    E->>B: 내용을 바꿔 재암호화한 메시지
    B->>B: 복호화 성공, 기존 Alice 서명 검증 실패
    Note over A,E: 인라인 서명·암호화도 잘못된 수신자에게는 내용이 보임
    A->>E: Alice가 서명하고 Eve 키에 암호화한 메시지
    E->>E: 복호화와 Alice 서명 검증 성공 — 기밀성은 이미 상실
    E->>B: 변조한 원문을 Eve가 새로 서명·암호화
    B->>B: Eve 서명은 유효하지만 Alice 지문과 달라 거부
    Note over A: 방어는 최초 암호화 전에 적용
    A->>A: recipient_matches() — 독립적으로 확인한 Bob 전체 지문 검사
    A->>A: Eve 키만 있는 후보 키링은 거부, 진짜 Bob 키는 허용
```

<a id="part07"></a>

## Part07 — 다른 사람의 키 인증을 언제 믿을 것인가?

모든 판단은 **Alice의 키링에서** 합니다. `Validity`는 해당 키·UID를 받아들일 근거,
`Ownertrust`는 그 소유자를 다른 키의 인증자로 믿을 정도입니다.
각 실험·비교 조건은 분리된 키링을 사용합니다.
Validity 코드: `q` = 검증 근거 부족, `m` = 부분 유효, `f` = 완전 유효.

### A. Alice가 Bob을 직접 확인했다

```mermaid
sequenceDiagram
    autonumber
    participant A as Alice 콘솔
    participant B as Bob 콘솔
    participant V as 새 검증자 콘솔
    B->>A: Bob 공개키
    A->>A: 별도 지문 확인 후 certify_key(local=True)
    loop Bob Ownertrust를 Unknown·Never·Marginal·Full로 각각 설정
        A->>A: set_ownertrust() 후 key_validity() 확인
        Note over A: Bob Validity는 모두 Full — Alice가 직접 인증했기 때문
    end
    A->>V: Bob 공개키를 일반 Export하여 전달
    V->>V: Import 후 확인 — Alice의 로컬 인증은 전달되지 않음
```

### B. Alice가 확인한 Bob이 Charlie를 인증했다

```mermaid
sequenceDiagram
    autonumber
    participant A as Alice 콘솔
    participant B as Bob 콘솔
    participant C as Charlie 콘솔
    B->>A: Bob 공개키
    A->>A: Bob 전체 지문 확인 후 로컬 인증 — Bob Validity Full
    C->>B: Charlie 공개키
    B->>B: Charlie 지문 확인 후 certify_key(local=False)
    B->>A: Bob의 배포 가능 인증이 붙은 Charlie 공개키
    A->>A: 인증 포함 공개키 Import
    Note over A: Alice는 Charlie를 직접 인증하지 않음
    loop Bob Ownertrust를 Unknown·Never·Marginal·Full로 각각 설정
        A->>A: 신뢰 DB 갱신 후 Charlie Validity 조회
        Note over A: 순서대로 q · q · m · f
    end
```

Bob의 Ownertrust가 Full일 때는 Bob의 Charlie 인증을 충분한 근거로 사용합니다.
Marginal 인증자 한 명은 `marginals-needed=3`을 충족하지 못합니다.

### C. 부분 신뢰 인증자가 세 명이면 어떻게 되는가

```mermaid
sequenceDiagram
    autonumber
    participant A as Alice 콘솔
    participant I1 as 인증자 1 콘솔
    participant I2 as 인증자 2 콘솔
    participant I3 as 인증자 3 콘솔
    Note over A,I3: 검사기가 추가 키 생성, 모든 인증자는 동일한 Charlie 키·UID를 인증
    A->>A: 세 인증자의 키를 직접 인증하고 Ownertrust를 모두 Marginal로 설정
    I1->>I1: Charlie 키에 배포 가능 인증
    I2->>I2: Charlie 키에 배포 가능 인증
    I3->>I3: Charlie 키에 배포 가능 인증
    I1->>A: Charlie에 대한 첫 인증
    A->>A: 인증 1개인 독립 조건 — Charlie Validity m
    I2->>A: Charlie에 대한 두 번째 인증
    A->>A: 인증 2개인 독립 조건 — Charlie Validity m
    I3->>A: Charlie에 대한 세 번째 인증
    A->>A: 인증 3개인 독립 조건 — Charlie Validity f
```

### D. Charlie 키가 유효하면 Charlie의 인증도 자동으로 믿는가

```mermaid
sequenceDiagram
    autonumber
    participant A as Alice 콘솔
    participant B as Bob 콘솔
    participant C as Charlie 콘솔
    participant D as Dave 콘솔
    A->>A: Bob 키 로컬 인증, Bob Ownertrust Full
    C->>B: Charlie 공개키
    B->>A: Bob이 인증한 Charlie 공개키
    A->>A: Charlie Validity Full
    D->>C: Dave 공개키
    C->>A: Charlie가 인증한 Dave 공개키
    A->>A: 조건 1 — Charlie Ownertrust Unknown
    Note over A: Charlie Validity f이지만 Dave Validity q
    A->>A: 조건 2 — Charlie Ownertrust Full
    Note over A: Charlie Validity f, Dave Validity f
```

<a id="part08"></a>

## Part08 — 키를 폐기하면 이미 유출된 메시지도 보호되는가?

Alice의 키링을 복제해 **폐기 정보를 받는 경우와 받지 않는 경우**를 비교합니다.
유출 자료는 Bob의 암호화 개인 서브키와 사용에 필요한 비밀번호입니다.
서명용 개인 주키는 유출하지 않습니다.

```mermaid
sequenceDiagram
    autonumber
    participant A as Alice 갱신 콘솔
    participant S as Alice 미갱신 콘솔
    participant B as Bob 콘솔
    participant E as Eve 실험 콘솔
    Note over A,S: 처음에는 같은 Bob 공개키·로컬 인증을 가진 독립 키링
    loop 서로 다른 과거 메시지 3개
        A->>B: 메시지마다 새로운 K로 암호화하여 전달
        A->>E: Eve가 같은 암호문을 수집했다고 가정
        E->>E: Bob 개인키 없음 — 복호화 실패
    end
    Note over B,E: 유출 재현 — 검사기가 컨테이너 비공개 임시 영역에서만 복사
    B-->>E: export_secret_key() — 암호화 개인 서브키와 비밀번호 유출
    E->>E: Bob 주키로 서명 시도 — 서명용 개인 주키가 없어 실패
    E->>E: 수집한 과거 암호문 3개 복호화 — 모두 성공
    B->>A: 미리 생성한 Bob 주키 폐기 인증서 배포
    A->>A: apply_revocation() — 폐기 정보를 로컬 키링에 반영
    A->>A: Bob에게 새 암호화 시도 — 폐기 키라 거부
    Note over S: 폐기 정보를 받지 않은 키링은 그대로
    S->>S: Bob에게 새 암호화 시도 — 성공
    B->>E: 같은 폐기 인증서 배포
    E->>E: apply_revocation() 후 과거 암호문 다시 복호화
    Note over E: 여전히 모두 성공 — 유출된 복호화 키는 사라지지 않음
```
