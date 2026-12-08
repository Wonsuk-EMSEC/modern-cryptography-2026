# Lab05: OpenPGP를 이용한 파일 암호화와 전자서명

**한국어** | [English](../../en/labs/lab05/README.md)

**예상 소요 시간:** 6–8시간, 2–3차시. **실행 환경:** 수업용 Docker.

**Alice가 Bob에게 파일을 보냅니다. Bob만 읽게 하려면 무엇이 필요하고,
Bob은 그 파일을 정말 Alice가 보냈는지 어떻게 확인할까요?**
이번 실습에서는 직접 파일을 암호화하고 서명한 뒤, Eve가 공개키를 바꿔치기하거나
개인키를 얻었을 때 무엇이 달라지는지 관찰합니다. Charlie는 다중 수신자와
신뢰 경로 실험에 참여합니다.

- **할 일:** 여덟 Part의 Python TODO에서 GnuPG 호출, 키 선택, 결과 해석과
  수락·거부 조건을 구현합니다. 암호 알고리즘 연산은 GnuPG가 수행합니다.
- **확인할 결과:** 정상 전달에서는 Bob이 원문을 복구하고 Alice의 서명을 확인합니다.
  변조·송신자 사칭은 거부되는지, 키 바꿔치기·개인키 유출에는 어떤 보호가 필요한지 비교합니다.
- **시작할 곳:** [환경 준비](#환경-준비와-실행-순서)를 마친 뒤
  [Part01 안내](part01/README.md)를 따라 `starter/keys.py`의 `create_identity`와
  `export_public_key`를 먼저 구현합니다. 그다음 `setup`으로 실습 키를 준비하세요.

## 실습 구성

Lab02의 대칭키 암호, Lab03의 전자서명, Lab04의 신뢰를 파일 전달에 연결합니다.
아래 순서로 진행하며 각 Part의 README에서 구현 방법과 체크포인트 질문을 확인하세요.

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

이 실습은 RSA 3072비트·AES-256·SHA-256을 사용하는 **RFC 4880 호환성 실습**이며,
현대 OpenPGP의 권장 구성을 뜻하지 않습니다. 공통 도구의 설정을 유지하세요.
키 설정과 패킷 형식의 상세 설명은 [Part01](part01/README.md)·[Part02](part02/README.md)에 있습니다.

## 자료와 실습 경계

- 각 [Part 안내](part01/README.md)와 해당 `starter/`·`tests/`: 학생 코드와 Part별 검사.
- [common.py](common.py): 격리된 키링·비밀번호 파일로 GnuPG를 실행하는 공통 도구.
- [data/message.txt](data/message.txt), [data/notice.txt](data/notice.txt): 합성 입력.
- [제출 보고서 양식](REPORT_TEMPLATE.md): 측정과 체크포인트 질문 답변 기록.

Alice, Bob, Charlie, Eve는 가상의 참여자입니다. Eve는 Bob과 같은 이름·이메일의
UID를 사용하지만 다른 키를 보유합니다. 제공된 합성 자료와 이 실습에서 생성한
키만 사용하세요. 개인 키링, 실제 계정, 외부 메일 서버와 공개 키 서버는
사용하지 않습니다. Part01–08의 모든 암호 연산은 Docker 안에서 실행합니다. 문서 마지막의
Thunderbird 이메일 선택 과제는 실제 개인 메일을 사용하는 별도 예외입니다.

개인키와 비밀번호는 컨테이너 내부 `/tmp`에, 공개 결과는
`labs/lab05/output/checker/exchange/`에 저장됩니다. 개인키·비밀번호·원시 세션 키를
공유 폴더나 보고서에 넣지 마세요. 키 유출 실험도 생성한 연습 자료로만 수행하며,
폐기 인증서는 Part08에서 배포할 때까지 비공개로 보관합니다.

## 환경 준비와 실행 순서

```mermaid
flowchart LR
    A["Docker 환경 준비"] --> B["자료 검사 · make test"]
    B --> C["Part01 · create_identity와 export_public_key 구현"]
    C --> D["setup · 네 참여자의 키 준비"]
    D --> E["나머지 함수 구현 → 해당 Part 검사 · Part01–08"]
```

`make test` 통과는 실습 완료를 뜻하지 않습니다.

아래 자동 검사는 `course` 컨테이너 하나에서 네 참여자의 키링을 분리해 실행합니다.
뒤에 나오는 네 역할 컨테이너는 역할별로 직접 관찰할 때 사용하는 별도 실행 방식입니다.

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
보고서에 실제 GnuPG 버전과 사용한 옵션을 기록하세요. 키 선택과 신뢰 검증은
각 Part의 안내를 따르며, 신뢰 검사 우회는 Part06의 지정된 공격 실험에서만 사용합니다.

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

자동 검사에서는 검사기가 참여자별 동작을 실행합니다. 역할 컨테이너는 Alice에서
암호화하고 Bob에서 복호화하는 과정을 각 터미널에서 직접 관찰할 때 사용합니다.
**Part01–08의 구현과 자동 검사는 `course` 하나로 진행할 수 있습니다.**

각 역할의 터미널에서 공개키·암호문을 `/exchange`에 저장하면,
다른 역할의 터미널에서 그 파일을 가져와 사용할 수 있습니다.

```mermaid
flowchart LR
    alice["Alice 터미널<br/>lab05-alice"] <--> exchange["공유 폴더 /exchange<br/>공개키 · 암호문"]
    charlie["Charlie 터미널<br/>lab05-charlie"] <--> exchange
    exchange <--> bob["Bob 터미널<br/>lab05-bob"]
    exchange <--> eve["Eve 터미널<br/>lab05-eve"]
```

화살표는 공유 파일을 읽고 쓰는 관계이며, 개인키는 각 컨테이너 내부 `/tmp`에 따로 보관합니다.

먼저 **호스트의 저장소 루트**에서 네 컨테이너를 시작하세요.

```console
mkdir -p labs/lab05/output/manual-exchange
docker compose -f docker/compose.yml --profile lab05 up -d lab05-alice lab05-bob lab05-charlie lab05-eve
```

<a id="role-terminals"></a>

**역할별 터미널 열기:** Alice와 Bob을 관찰한다면 터미널 탭 두 개를 열면 편합니다.
각 탭의 호스트 셸에서 저장소 루트로 이동한 뒤, 아래 명령 중 해당 역할의 명령 하나만
실행하세요. `course` 컨테이너 안에서 입력하는 명령이 아닙니다.

| 터미널 탭 | 접속 명령 |
|---|---|
| Alice | `docker compose -f docker/compose.yml exec lab05-alice bash` |
| Bob | `docker compose -f docker/compose.yml exec lab05-bob bash` |
| Charlie · 필요할 때 추가 | `docker compose -f docker/compose.yml exec lab05-charlie bash` |
| Eve · 필요할 때 추가 | `docker compose -f docker/compose.yml exec lab05-eve bash` |

네 탭을 모두 열 필요는 없습니다. 한 탭만 쓴다면 `exit`로 호스트에 돌아온 뒤
다른 역할의 접속 명령을 실행하세요. `exit`는 접속한 셸만 닫으므로 컨테이너는
계속 실행됩니다. 탭 이름을 역할 이름으로 지정하면 구분하기 쉽습니다.

**각 역할의 초기화:** Part01의 `create_identity`와 `export_public_key`를 구현한 뒤,
접속한 각 역할의 컨테이너에서 아래 명령을 실행하세요. 소스는 공유하므로 역할마다
코드를 다시 작성할 필요는 없지만, 키는 역할별로 `init`해야 합니다.

```console
cd /workspace
python3 -m labs.lab05.actor init
python3 -m labs.lab05.actor gpg -- --list-keys
python3 -m labs.lab05.actor gpg -- --list-secret-keys
```

처음 실행하는 `init`은 비어 있지 않은 실습용 비밀번호를 두 번 입력받습니다.
역할별 GnuPG 명령은 위의 `actor gpg --`를 통해 실행하세요.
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
명령·공개 결과·측정값과 **각 Part README의 체크포인트 질문 전체 답변**을 제출하세요. 실제 GnuPG 버전과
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
