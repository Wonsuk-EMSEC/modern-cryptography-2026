# Lab05: OpenPGP를 이용한 파일 암호화와 전자서명

**한국어** | [English](../../en/labs/lab05/README.md)

**예상 소요 시간:** 6–8시간, 2–3차시. **실행 환경:** 수업용 Docker.
여덟 Part를 모두 수행합니다. 암호 알고리즘은 GnuPG로 실행하고, Python 3의
TODO에서 도구 호출·키 선택·상태 해석·수락 정책을 구현합니다.

## 학습 목표와 호환성 범위

Lab02의 대칭키 암호, Lab03의 RSA와 전자서명, Lab04의 신뢰를 실제 파일 전달에
연결합니다. 암호화와 송신자 인증의 차이, 하이브리드 암호화의 효율성, 공개키
바꿔치기, Web of Trust, 개인키 유출과 폐기의 영향을 실험합니다.

이번 실습은 **RFC 4880의 v4 RSA 키·패킷 형식을 사용하는 호환성 실습**입니다.
일반 RSA 알고리즘과 [SC] 주키·[E] 서브키의 Key Flags를 사용합니다.
RSA 3072비트, AES-256, SHA-256 메시지 서명, 압축 비활성화, `pgp` 신뢰 모델을 명시합니다.
RSA 메시지 서명은 **RSASSA-PKCS1-v1_5**, 세션 키 보호는
**RSAES-PKCS1-v1_5**이며 Lab03의 RSA-PSS와 구분합니다.
현행 [RFC 9580](https://www.rfc-editor.org/rfc/rfc9580.html)은 현대 OpenPGP의
기준으로 RFC 4880을 대체하며, [§12.4](https://www.rfc-editor.org/rfc/rfc9580.html#section-12.4)는
새 RSA 키 생성을 권장하지 않습니다. 이 수업의 RSA·SEIPD v1 구성을 현대
권장 구성으로 해석하지 마세요. 타원곡선 연산은 다루지 않습니다.

SHA-256 메시지 서명과 달리 v4 지문과 SEIPD v1 MDC에는 SHA-1이 사용됩니다.
키 버전과 개별 패킷 버전은 별개입니다. 다음 형식은 옵션을 지정했다는 이유로
가정하지 말고 실제 생성 파일의 패킷 분석으로 확인합니다.

| Component | Format |
|---|---|
| Primary Key and Subkey | Version 4 |
| Public-Key Encrypted Session Key | PKESK version 3, Tag 1 |
| Encrypted Data | SEIPD version 1, Tag 18, MDC |
| Message Signature | Signature version 4, Tag 2, SHA-256 |
| One-Pass Signature | Tag 4 |
| Literal Data | Tag 11 |

SEIPD v2와 AEAD는 [Part02](part02/README.md)에서 이론적으로만 소개합니다.
`--rfc4880` 등 설치 버전이 지원하는 옵션을 확인하고, `--force-mdc` 같은
호환성 옵션 하나만으로 실제 형식을 입증하지 마세요. 정상 실습에서 무결성
검사를 끄거나 신뢰 검사를 일괄적으로 우회하지 않습니다.

확인 환경 GnuPG 2.4.4에서는 수신자 키의 기본 자기서명 AEAD 선호 때문에
`--rfc4880`만 지정해도 **초안 형식의 Tag 20 AEAD**가 생성되었습니다. 이는
RFC 9580의 SEIPD v2(Tag 18)와 다른 형식입니다. 공통 래퍼는 키 생성에
`--default-preference-list 'AES256 SHA256 Uncompressed'`를 함께 지정합니다.
AEAD 선호 항목을 광고하지 않고 MDC 지원은 유지한 새 키에서 실제
PKESK v3(Tag 1)·SEIPD v1(Tag 18)을 확인했습니다. 구형 `--force-mdc`는
이 환경에서 효과가 없으므로 형식 선택의 근거로 삼지 않습니다.
**기존 키의 자기서명 선호는 자동으로 바뀌지 않습니다.** 이전 자료가 있으면
아래의 새 작업 공간 준비 절차로 키를 다시 생성하고 패킷을 재확인하세요.

| Part | 주제 | 주요 구현과 관찰 |
|---|---|---|
| [01](part01/README.md) | Key Generation and Exchange | RSA 주키·암호화 서브키 생성, 공개키 교환과 전체 지문 |
| [02](part02/README.md) | Hybrid Encryption and Packet Analysis | 패킷 분석, Armor, 세션 키, 변조 거부 |
| [03](part03/README.md) | Multiple Recipients | 1·2·3명 수신자와 3가지 파일 크기 비교 |
| [04](part04/README.md) | Digital Signature | 분리 서명, 변조, 서명 유효성과 신원 |
| [05](part05/README.md) | Sign and Encrypt | 실제 인라인 서명·암호화와 송신자 검증 |
| [06](part06/README.md) | Public Key Substitution Attack | Bob과 같은 UID를 가진 Eve의 중간자 공격 |
| [07](part07/README.md) | Web of Trust | 키 인증, Ownertrust, Key Validity |
| [08](part08/README.md) | Key Revocation and Forward Secrecy | 개인키 유출, 폐기 정보 배포, 과거 메시지 복호화 |

## 자료와 실습 경계

- 각 [Part 안내](part01/README.md)와 해당 `starter/`·`tests/`: 학생 코드와 Part별 검사.
- [student.py](student.py): Part별 함수를 공통 도구에 연결하는 파일. 학생 TODO는 각 Part의 코드에 있습니다.
- [common.py](common.py): 격리된 키링·비밀번호 파일로 GnuPG를 실행하는 공통 도구.
- [setup.py](setup.py): 학생의 Part01 함수를 호출해 실행 자료를 준비하는 도구.
- [check.py](check.py): 실제 암·복호화와 거부 사례를 검사하는 도구.
- [data/message.txt](data/message.txt), [data/notice.txt](data/notice.txt): 합성 입력.
- [제출 보고서 양식](REPORT_TEMPLATE.md): 측정과 확인 질문 답변 기록.

Alice, Bob, Charlie, Eve는 가상의 참여자입니다. Eve는 Bob과 같은 이름·이메일의
UID를 사용하지만 다른 키를 보유합니다. 제공된 합성 자료와 이 실습에서 생성한
키만 사용하세요. 개인 키링, 실제 계정, 외부 메일 서버와 공개 키 서버는
사용하지 않습니다. Part01–08의 모든 암호 연산은 Docker 안에서 실행합니다. 문서 마지막의
Thunderbird 이메일 선택 과제는 실제 개인 메일을 사용하는 별도 예외입니다.

자동 검사에서 개인키와 참여자별 비밀번호 파일은 컨테이너 내부의
`/tmp/course-lab05/<session>/actors/<name>/`에 각각 보관됩니다. 비밀번호 파일의
권한은 소유자만 읽고 쓸 수 있는 `0600`입니다. 저장소의
`labs/lab05/output/checker/exchange/`에는 교환할 공개 자료만 둡니다. 개인키·비밀번호·
원시 세션 키를 저장소, 공유 폴더, 실행 로그나 보고서에 넣지 마세요.
Part02·03·08의 세션 키 추출과 Part08의 개인키 유출은 **실행 중 생성한 연습
자료에 한해 의도적으로 수행**합니다. 비교 결과나 성공 여부만 기록합니다.
폐기 인증서는 Part08에서 의도적으로 배포할 때까지 개인 영역에 보관합니다.

## 환경 준비와 실행 순서

Docker를 실행한 뒤 **호스트의 저장소 루트**에서 공통 이미지를 다시 빌드하세요.
GnuPG는 Dockerfile에 포함되어 있어 별도 패키지 설치가 필요하지 않습니다.

```console
docker compose -f docker/compose.yml build course
docker compose -f docker/compose.yml up -d course
docker compose -f docker/compose.yml exec course bash
```

이후 명령은 **course 컨테이너의 `/workspace`**에서 실행합니다.

```console
cd /workspace
gpg --version
make -C labs/lab05 test
```

2026-12-08 공통 이미지 확인 환경은 GnuPG **2.4.4**, libgcrypt **1.10.3**입니다.
자신의 빌드에서도 버전을 직접 확인하고 실제 패킷 관찰값을 기록하세요.

`make test`는 자료와 실행 도구를 검사하므로 TODO가 남아 있어도 통과해야 합니다.
보고서에 실제 GnuPG 버전과 알고리즘·호환성 옵션을 기록하세요. 수신자와 서명자는
이메일이나 짧은 Key ID 대신 전체 주키 지문으로 지정합니다.
정상 암호화는 수신자 전체 지문을 별도 신뢰 기준과 비교한 뒤 로컬 인증하여
실행합니다. Part07 이전에는 제공된 준비 도구가 격리된 송신자 키링에서 지문
확인·로컬 인증을 준비하고, Part07에서 그 동작과 Ownertrust를 직접 구현해
비교합니다. `allow_untrusted=True`는 Part06의 명시된 공격 재현 호출에서만
허용합니다. 공통 래퍼와 정상 전달은 PGP 신뢰 정책을 유지합니다.

먼저 [Part01 학생 코드](part01/starter/keys.py)에서 `create_identity`와
`export_public_key`를 구현하세요. 준비 도구도 이 함수를 사용하므로 아직 TODO이면
키 준비가 실패하는 것이 정상입니다. 키 생성·비밀번호 처리의 입력 계약은
학생 파일과 공통 도구의 docstring을 따릅니다. 비밀번호를 출력하지 마세요.

```console
python3 -m labs.lab05.setup --output labs/lab05/output/checker
```

다음으로 나머지 Part01 함수와 Part02–08 함수를 차례대로 구현하고 검사합니다.
각 Part 디렉토리에는 `README.md`, `starter/`, `tests/`가 있습니다.
상세 과제와 직접 실행 명령은 위 표의 Part별 안내를 따릅니다.
공통 데이터와 Docker 설정은 공유하며, Part03은 Part02 함수를 재사용합니다.

```console
python3 -m labs.lab05.check --part 1
python3 -m labs.lab05.check --part 2
python3 -m labs.lab05.check --part 3
python3 -m labs.lab05.check --part 4
python3 -m labs.lab05.check --part 5
python3 -m labs.lab05.check --part 6
python3 -m labs.lab05.check --part 7
python3 -m labs.lab05.check --part 8
```

`make -C labs/lab05 grade PART=1`로도 Part를 지정할 수 있습니다. 함수는 뒤의
Part에서 재사용하므로 앞선 구현이 필요합니다. 검사 출력은 로컬 피드백이며,
정해진 문자열만 출력하는 것으로 통과할 수 없습니다. 출력에 안내되는 산출물
경로에서 공개 패킷 기록과 측정값을 관찰하세요.

기본 작업 공간은 `labs/lab05/output/checker`입니다. 공개 산출물은 이 경로의
`exchange/checks/partNN-.../`에, 개인 검증자 키링은 해당 실행의 컨테이너 내부
`/tmp/course-lab05/<session>/checks/`에 보관됩니다. 다음 공개 파일을 관찰에
사용할 수 있습니다.

| Part | 주요 공개 산출물 |
|---|---|
| 01 | `keys.colons`, `key-format.json`, `alice-public.asc`, `bob-public.asc` |
| 02 | `message-packets.txt`, `message-format.json`, `message.asc`, `dearmored.gpg`, `session-only.txt`, 거부 상태 기록 |
| 03 | `measurements.csv`, 크기·수신자 수별 `*-packets.txt` |
| 04 | `valid-unknown-identity.status.txt`, `changed-document.status.txt`, `unknown-key.status.txt` |
| 05 | `signed-encrypted-packets.txt`, `signed-encrypted-format.json`, `decisions.csv`, `alice-authenticated.txt` |
| 06 | `untrusted-key-warning.status.txt`, `eve-captured.txt`, `bob-received.txt`, `bob-modified.txt` |
| 07 | `direct-certification.csv`, `indirect-validation.csv`, `marginal-introducers.csv`, `multi-depth-chain.csv`, `trust-results.csv`, 원시 trustdb 관찰 기록 |
| 08 | `old-message-*.gpg`, `after-compromise-*.txt`, `after-revocation-*.txt`, 의도적으로 배포한 `bob-revocation.asc` |

준비 도구는 기존 출력 디렉토리를 덮어쓰지 않습니다. 컨테이너를 재생성해
개인 영역의 키가 사라졌거나 새 실험이 필요하면 새로운 출력 경로를 사용하고,
검사에도 같은 경로를 전달하세요. 연습 키는 생성 후 하루가 지나면 만료되므로
그 이후의 수업에서도 새 작업 공간을 준비합니다.

```console
python3 -m labs.lab05.setup --output labs/lab05/output/checker-session02
python3 -m labs.lab05.check --part 1 --workspace labs/lab05/output/checker-session02
```

### 네 역할 컨테이너에서 직접 관찰하기

자동 검사와 별도로 역할을 나누어 관찰할 때는 같은 공통 이미지를 사용하는
네 컨테이너를 시작할 수 있습니다. **호스트의 저장소 루트**에서 실행하세요.

```console
mkdir -p labs/lab05/output/manual-exchange
docker compose -f docker/compose.yml --profile lab05 up -d lab05-alice lab05-bob lab05-charlie lab05-eve
docker compose -f docker/compose.yml --profile lab05 exec lab05-alice bash
```

열린 **Alice 컨테이너**에서 Part01 함수를 구현한 뒤 실행하세요.

```console
cd /workspace
python3 -m labs.lab05.actor init
python3 -m labs.lab05.actor gpg -- --list-keys
python3 -m labs.lab05.actor gpg -- --list-secret-keys
```

처음 실행하는 `init`은 비어 있지 않은 실습용 비밀번호를 두 번 입력받습니다. 나머지 역할도
서비스 이름을 `lab05-bob`, `lab05-charlie`, `lab05-eve`로 바꾸어 같은 절차를
수행합니다. 역할별 GnuPG 명령은 위의 `actor gpg --`를 통해 실행하세요.
`GNUPGHOME=/tmp/lab05/gnupg`는 각 컨테이너의 독립적인 tmpfs에 있고,
교환 자료는 `/exchange`를 통해 전달합니다. 호스트의 대응 경로는
`labs/lab05/output/manual-exchange/`이며 자동 검사 자료와 분리됩니다.
공개키는 `/exchange/public/`, 공개
역할 정보는 `/exchange/actors/`에 생성됩니다. 개인키와 비밀번호는 공유하지
않습니다. 컨테이너를 재생성하면 키가 없어지므로 다시 준비하고 전체 지문을
재확인해야 합니다. 자동 검사와 역할별 컨테이너의 키는 별도 실험 자료입니다.
이 래퍼는 배치 실행용이므로 각 Part에서 참고 기능으로 열거한 대화형
`--full-generate-key`·`--edit-key`를 그대로 실행하지 말고, 키 생성은 `init`과
TODO 함수로, 신뢰 변경은 Part07의 TODO 함수로 수행하세요.


## 제출과 종료

[보고서 양식](REPORT_TEMPLATE.md)에 따라 수정한 학생 소스, 여덟 Part의 실행
명령·공개 결과·측정값과 **각 Part README의 확인 질문 전체 답변**을 제출하세요. 실제 GnuPG 버전과
호환성 옵션, 실패하거나 재현하지 못한 항목도 기록합니다. 원시 세션 키,
개인키·비밀번호·전체 개인 키링은 제출하지 않습니다. 교수자는 새로운 실행
자료와 소스 검토로 평가할 수 있습니다.

컨테이너 셸에서 `exit`한 뒤 **호스트의 저장소 루트**에서 종료합니다.

```console
docker compose -f docker/compose.yml --profile lab05 down
```

실습용 비공개 자료는 컨테이너의 임시 영역에만 존재합니다. 다음 실험에서
키가 바뀌면 공개 지문과 신뢰 관계도 다시 확인하세요.

## 참고 자료

- [강의 PDF: 실제 44페이지](%236_Crypto%20Application_Email%20Encryption.pdf)

- [RFC 4880: 이 실습의 호환성 메시지 형식](https://www.rfc-editor.org/rfc/rfc4880.html)
- [RFC 9580: 현대 OpenPGP 규격](https://www.rfc-editor.org/rfc/rfc9580.html)
- [GnuPG 명령 설명](https://www.gnupg.org/documentation/manuals/gnupg/Operational-GPG-Commands.html)
- [GnuPG 키 관리](https://www.gnupg.org/documentation/manuals/gnupg/OpenPGP-Key-Management.html)
- [GnuPG 상태 출력과 레코드 형식](https://github.com/gpg/gnupg/blob/master/doc/DETAILS)

## 선택 과제: OpenPGP Email Challenge (+5 Bonus Points)

강의 PDF 실제 41–44페이지의 **OpenPGP Key Distribution**, **PGP/MIME and
S/MIME**, **OpenPGP vs. S/MIME**, **OpenPGP Email to Your Instructor**와 연결합니다.
이 과제는 Part01–08의 Docker 전용 합성 실험과 별개로, 학생이 자신의 Thunderbird와
실제 메일 계정을 사용하는 선택 과제입니다. 실습용 키를 실제 계정에 재사용하지
말고, RSA·SEIPD v1 호환성 설정을 실제 이메일에 강제하지 않습니다.

| 항목 | 값 |
|---|---|
| Recipient | `beb0396@korea.ac.kr` |
| Subject | `[Lab05] OpenPGP` |
| Instructor's Key ID | `0x4E1EF00A3F52719F` |
| Keyserver | [keys.openpgp.org](https://keys.openpgp.org/) |
| Bonus | +5 points |

1. Thunderbird에서 자신의 개인 OpenPGP 키를 생성하거나 적절한 키를 가져옵니다.
2. 지정된 Keyserver에서 교수자 Key ID로 공개키를 검색합니다.
3. 수업 공지·대면 확인 등 신뢰하는 별도 경로로 교수자의 **전체 Fingerprint**를 확인합니다.
4. 확인한 공개키를 Import하고 Thunderbird의 Key Acceptance를 설정합니다.
5. 위 수신자·제목으로 메일을 작성하고 **암호화와 전자서명을 모두** 활성화합니다.
6. 본문에 이름, 학번, 수업 개선 의견을 포함합니다.
7. 교수자가 서명을 확인할 수 있도록 자신의 공개키를 제공하거나 접근 방법을 안내합니다.
8. 수신자·지문·보호 설정을 재확인한 뒤 학생이 직접 전송합니다.

교수자의 전체 지문은 이 자료에 제공되지 않았습니다. Key ID는 검색용이며
신원을 증명하지 않으므로 지문을 추측하지 말고 확인한 뒤 수락하세요.
Thunderbird의 **Key Acceptance는 GnuPG Web of Trust와 같은 신뢰 모델이
아닙니다**. 실제 메일 전송은 자동화하지 않습니다. 끝난 뒤 계정·키 설정을
검토하고 비밀번호나 개인키를 보고서에 포함하지 마세요.
[Thunderbird 공식 OpenPGP 안내](https://support.mozilla.org/en-US/kb/openpgp-thunderbird-howto-and-faq)
