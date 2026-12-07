# Lab05 제출 보고서

**한국어** | [English](../../en/labs/lab05/REPORT_TEMPLATE.md)

여덟 Part의 구현 소스·실행 증빙과 **각 Part README의 확인 질문 전체 답변**을
제출하세요. 아래 표는 실제로 관찰한 값으로 채우고 실패·재현하지 못한 항목도
기록합니다. 원시 세션 키, 개인키, 비밀번호, 전체 개인 키링은 제출하지 않습니다.

- 이름 / 학번:
- 제출 소스 경로 및 버전:
- Docker 이미지와 Python·GnuPG 버전:
- 알고리즘·압축·패킷 호환성·신뢰 모델 옵션과 실제 형식 검증 결과:
- 관련 강의 PDF 실제 페이지·장표 제목과 추가 이론의 연결:
- 사용한 실행 경로: course 자동 검사 / 네 역할 컨테이너 / 둘 다:
- 준비 명령과 공개 산출물 경로:

## Part01: Key Generation and Exchange

- [Part01 README](part01/README.md)의 확인 질문 전체 답변:
- 수정한 [학생 코드](part01/starter/keys.py)와 버전:
- Alice·Bob·Charlie·Eve의 공개 UID·주키 전체 지문, 주키와 서브키의 용도·크기:
- 공개키 Export·Import 및 `primary_fingerprints` 검사 결과:
- Public Keyring과 Secret Keyring의 공개 메타데이터 비교:
- 별도 신뢰 경로의 지문 기준, 검증과 정상 수신자 로컬 인증 방법:
- Subkey Binding Signature, v4 SHA-1 지문·Long Key ID, 실제 저장 위치의 관찰:
- 개인키 비밀번호 보호·파일 권한과 폐기 인증서 준비 여부의 확인 방법:
- 검사 명령과 실제 결과:

## Part02: Hybrid Encryption and Packet Analysis

- [Part02 README](part02/README.md)의 확인 질문 전체 답변:
- 수정한 [학생 코드](part02/starter/encryption.py)와 버전:
- Alice → Bob 암호화, Bob 복호화와 원본 비교 결과:
- Alice·Eve의 복호화 실패 증빙:
- 동일 파일의 두 암호문 비교와 해석:
- Binary·ASCII Armor의 크기와 `--dearmor` 관찰:
- Tag 1·18·11과 PKESK v3·SEIPD v1·압축 비활성화를 확인한 패킷 기록:
- AES-256 식별자·세션 키 길이 확인 결과(키 값 제외), SHA-1 MDC와 SHA-256 메시지 서명 구분:
- 세션 키 추출 성공 여부 및 개인키 없는 키링의 세션 키 단독 복호화 결과:
- 암호화 데이터 변조 위치의 설명과 무결성 거부 결과:
- 검사 명령과 실제 결과:

## Part03: Multiple Recipients

- [Part03 README](part03/README.md)의 확인 질문 전체 답변:
- 사용한 [Part03 연결 코드](part03/starter/recipients.py)와 수정한 [Part02 암호화 코드](part02/starter/encryption.py):
- Charlie 키 준비·공개키 교환 결과:
- 각 구성에서 지정된 모든 수신자의 원본 일치 검사:
- 같은 암호문의 수신자 간 세션 키 일치 여부와 별도 암호문 사이 비교:
- `measurements.csv`와 다음 아홉 구성의 실제 측정값:

| File size | Recipients | PKESK count | SEIPD count | Ciphertext size |
|---|---|---|---|---|
| 1 KiB | Bob | | | |
| 1 KiB | Bob, Charlie | | | |
| 1 KiB | Alice, Bob, Charlie | | | |
| 1 MiB | Bob | | | |
| 1 MiB | Bob, Charlie | | | |
| 1 MiB | Alice, Bob, Charlie | | | |
| 10 MiB | Bob | | | |
| 10 MiB | Bob, Charlie | | | |
| 10 MiB | Alice, Bob, Charlie | | | |

- Binary·압축 비활성화 확인과 수신자 추가 비용·파일 크기의 관계 분석:
- 강의 K1·K2 표기와 같은 세션 키를 수신자별로 보호하는 구조의 연결:
- 검사 명령과 실제 결과:

## Part04: Digital Signature

- [Part04 README](part04/README.md)의 확인 질문 전체 답변:
- 수정한 [학생 코드](part04/starter/signatures.py)와 버전:
- Alice 정상 서명, 변조 메시지, 변조 서명의 판정:
- Eve 서명의 수학적 유효성과 실제 서명자 주키 전체 지문:
- 공개키 부재와 신원 신뢰 미설정의 결과 비교:
- 판정에 사용한 프로세스 반환값·기계 판독 상태:
- 전체 지문 고정과 서명 서브키를 주키에 연결한 방법:
- Lab03 RSA-PSS와 OpenPGP RSASSA-PKCS1-v1_5의 구분:
- 검사 명령과 실제 결과:

## Part05: Sign and Encrypt

- [Part05 README](part05/README.md)의 확인 질문 전체 답변:
- 수정한 [학생 코드](part05/starter/messages.py)와 버전:
- Alice와 Eve가 각각 Bob에게 암호화만 한 메시지의 복호화 결과:
- 실제 인라인 서명·암호화 메시지의 생성과 검증 결과:
- 외부 Tag 1·18 및 복호화 이후 내부 Tag 4·11·2의 관찰 기록:
- Alice가 보냈다고 주장하는 Eve 메시지의 복호화·서명 유효성·발신자 수락을 구분한 결과:
- 검증 실패 평문의 처리 방법:
- `decisions.csv`와 세 보호 방식의 네 판정 비교:

| Mode | Decryption success | Ciphertext integrity/MDC | Signature validity | Expected sender identity |
|---|---|---|---|---|
| Encryption Only | | | | |
| Signature Only | N/A | N/A | | |
| Sign and Encrypt | | | | |

- 검사 명령과 실제 결과:

## Part06: Public Key Substitution Attack

- [Part06 README](part06/README.md)의 확인 질문 전체 답변:
- 수정한 [학생 코드](part06/starter/substitution.py)와 버전:
- 동일 UID를 가진 Bob과 Eve의 전체 지문 비교:
- Alice의 별도 키링에 위조 공개키를 전달한 과정과 초기 신뢰 경고·상태:
- 신뢰 검사를 무시한 범위와 Eve의 복호화 결과:
- Eve가 실제 Bob 공개키로 재암호화한 메시지의 Bob 복호화 결과:
- 원문·Alice 서명을 그대로 중계한 경우와 메시지를 변조한 경우의 검증 비교:
- 인라인 서명·암호화 메시지에서 Eve의 열람과 Alice 사칭을 구분한 결과:
- 별도 신뢰 경로의 Bob 전체 지문으로 암호화 이전에 키 교체를 차단한 방법:
- 검사 명령과 실제 결과:

## Part07: Web of Trust

- [Part07 README](part07/README.md)의 확인 질문 전체 답변:
- 수정한 [학생 코드](part07/starter/trust.py)와 버전:
- Alice의 Ultimate 출발점과 실제 신뢰 정책 `1/3/5` 확인 기록:
- Local Certification과 Exportable Certification의 생성·전달 차이 증빙:
- A–D 별 독립 GNUPGHOME과 다른 신뢰 경로가 없다는 확인:
- 네 실험 CSV와 통합 `trust-results.csv`의 13개 조건, 원시 코드와 의미를 구분한 기록:

### Experiment A — Direct Certification

| Bob Ownertrust | Observed ownertrust value | Bob Validity code / meaning |
|---|---|---|
| Unknown | | |
| Never | | |
| Marginal | | |
| Full | | |

- 직접 로컬 인증 후 Bob Validity와 일반 Export 시 로컬 인증이 전달되지 않은 증빙:

### Experiment B — Indirect Key Validation

| Bob Ownertrust | Observed ownertrust value | Bob Validity | Charlie Validity code / meaning |
|---|---|---|---|
| Unknown | | | |
| Never | | | |
| Marginal | | | |
| Full | | | |

- Bob의 배포 가능 Charlie 인증, 같은 UID와 유효 인증 경로의 증빙:

### Experiment C — Three Marginal Introducers

| Valid marginal introducers | Target key / UID | Validity code / meaning |
|---|---|---|
| 1 | | |
| 2 | | |
| 3 | | |

- 서로 다른 인증자 세 키의 유효성과 Marginal Ownertrust 확인:

### Experiment D — Multi-depth Certification Chain

| Bob Ownertrust | Charlie Ownertrust | Charlie Validity | Dave Validity code / meaning |
|---|---|---|---|
| Full | Unknown | | |
| Full | Full | | |

- 일반 인증과 Trust Signature를 구분하고 자동 신뢰 위임이 아니라는 해석:

- 인증 서명·Ownertrust·Key Validity를 구분한 해석:
- Lab04의 CA·Trust Store·CRL/OCSP와 이번 신뢰 모델 비교:
- 검사 명령과 실제 결과:

## Part08: Key Revocation and Forward Secrecy

- [Part08 README](part08/README.md)의 확인 질문 전체 답변:
- 수정한 [학생 코드](part08/starter/revocation.py)와 버전:
- 여러 메시지의 세션 키가 서로 다른지에 대한 비교 결과:
- Eve의 과거 암호문 수집 가정과 유출 전 복호화 결과:
- 유출 범위: 암호화 서브키 [E]와 비밀번호만 사용 가능한 상태이며 주키 [SC]는 더미라는 가정:
- Eve의 과거 복호화 성공과 Bob 주키를 이용한 새 서명 실패를 비교한 증빙:
- 비공개 임시 영역 안에서만 개인키 유출을 재현한 방법:
- 유출 후 과거 메시지 복호화 결과:
- Bob 폐기 인증서의 준비·반영·Alice에게 배포를 구분한 실행 기록:
- 갱신된 Alice와 갱신 전 참여자의 새 암호화 결과:
- 폐기 이후 유출된 키의 과거 암호문 복호화 결과:
- 세션 키의 무작위성과 Forward Secrecy가 다른 이유:
- Signing Key·Encryption Subkey 유출, 주키·서브키 폐기와 만료의 범위 비교:
- 검사 명령과 실제 결과:

## 분석과 한계

- RSA·v4 키·SEIPD v1 호환성 실습과 현대 OpenPGP 권장 구성의 차이:
- 공개 지문 기준, 신뢰 모델과 공격자 가정:
- 컨테이너 재생성에 따른 임시 개인키 소멸과 재현 경로:
- 실패하거나 검증하지 못한 항목, 원인과 수정 내용:
