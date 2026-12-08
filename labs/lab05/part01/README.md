# Part01: Key Generation and Exchange

**한국어** | [English](../../../en/labs/lab05/part01/README.md)

[Lab05 공통 안내](../README.md) · [제출 보고서](../REPORT_TEMPLATE.md)

## 강의자료와의 연결

[#6_Crypto Application_Email Encryption.pdf](../%236_Crypto%20Application_Email%20Encryption.pdf)의 **실제 PDF 페이지**를 기준으로 합니다.
인쇄된 슬라이드 번호와 구분하세요. 관련 장표 제목은 다음과 같습니다.

- 22페이지: **Primary Key and Subkeys**
- 23페이지: **User ID, Key ID and Fingerprint**
- 24페이지: **Key Ring**
- 25페이지: **Key Management in GnuPG**

```mermaid
flowchart LR
    host["호스트 터미널<br/>컨테이너 시작·접속"] --> course["course 터미널<br/>setup · Part01 검사"]
    host -.-> alice["Alice 탭 · lab05-alice<br/>키 초기화·목록·지문 조회"]
    host -.-> bob["Bob 탭 · lab05-bob<br/>키 초기화·목록·지문 조회"]
```

자동 검사는 `course` 하나로 실행합니다. 역할별로 직접 관찰할 때는
[터미널 접속·초기화 안내](../README.md#role-terminals)에 따라 Alice·Bob 탭을 여세요.

## 준비와 수정할 파일

선행 Part는 없습니다. 먼저 아래의 키 생성·공개키 내보내기 함수를 구현하고 실습 자료를 준비합니다.

- [학생 코드: starter/keys.py](starter/keys.py)
- [검사 코드: tests/check.py](tests/check.py)
- [공통 GnuPG 도구](../common.py)와 [합성 입력](../data/)

아래 준비·검사 명령은 공통 안내의 환경 준비를 마친 **course 컨테이너의 `/workspace`**에서 실행합니다.
RSA 3072비트·AES-256·SHA-256의 호환성 설정과 공통 안내의 실습 범위를 따르세요.
제공된 실행 중 생성 자료만 사용하며 개인키·비밀번호·원시 세션 키를 저장소,
공유 폴더, 로그나 보고서에 남기지 않습니다.

처음 준비할 때는 `create_identity()`와 `export_public_key()`를 구현한 뒤 다음 명령을 한 번 실행하세요. 기존 작업 공간이 있으면 생략합니다. 재생성 시 새 출력 경로를 사용하는 규칙은 [공통 안내](../README.md)를 따릅니다.

```console
python3 -m labs.lab05.setup --output labs/lab05/output/checker
```

## 실행과 검사

```console
cd /workspace
python3 -m labs.lab05.part01.tests.check
```

`python3 -m labs.lab05.check --part 1` 또는
`make -C labs/lab05 grade PART=1`로도 같은 Part를 검사할 수 있습니다.
다른 작업 공간을 준비했다면 검사에 `--workspace`로 같은 경로를 전달하세요.
TODO가 남아 있으면 실패하는 것이 정상입니다. 출력에 안내되는 공개 산출물과
실패 사례를 관찰하고, 아래 Checkpoint Questions 전체에 답하세요.

## 배경

Primary Key [SC]와 Encryption Subkey [E]는 **서로 다른 RSA 키 쌍**입니다.
주키가 만든 Subkey Binding Signature가 서브키를 주키에 연결합니다. 일반 RSA
알고리즘과 Key Flags로 용도를 구분하며, 주키·서브키의 지문도 각각 계산됩니다.
v4 Fingerprint는 공개키 패킷에 기반한 **160비트 SHA-1 식별자(40자리 16진수)**이고,
Long Key ID는 그 지문의 하위 64비트입니다. 이는 메시지 서명에서 선택한
SHA-256과 별개입니다. [RFC 4880 §§5.2.1, 12.2](https://www.rfc-editor.org/rfc/rfc4880.html#section-12.2)

키 생성 시 공통 래퍼의 `--rfc4880`과
`--default-preference-list 'AES256 SHA256 Uncompressed'` 설정을 유지하세요.
수신자 자기서명에 광고한 선호도 메시지 형식 선택에 영향을 줍니다. 확인 환경
GnuPG 2.4.4의 기본 AEAD 선호가 남은 이전 키에서는 초안 Tag 20이 생성될 수
있으므로, 프로필 변경 전 키를 재사용하지 말고 **새 작업 공간에서 다시 생성**합니다.
이 프로필은 MDC 지원을 유지하며 실제 PKESK v3·SEIPD v1을 패킷으로 확인합니다.

공개키 저장소에는 자신의 공개키와 다른 참여자의 공개키가 함께 들어갈 수
있습니다. Ownertrust는 공개키와 별개의 로컬 정보입니다. 저장 파일·디렉토리는
GnuPG 버전과 keyboxd 설정에 따라 달라지므로 `pubring.kbx` 등의 이름만 보고
가정하지 말고 실제 환경을 관찰하세요. 공개키 Import는 신원 검증이 아닙니다.
정상 암호화에 쓸 키는 별도 경로의 전체 지문과 비교한 뒤 **로컬 인증**합니다.
화면에서 지문을 보는 동작과 인증 서명을 생성하는 동작을 구별하세요.

## 실습 내용

**목표:** PGP 키 구조와 공개키 배포를 이해합니다. `create_identity()`,
`export_public_key()`, `import_key()`, `primary_fingerprints()`를 구현하세요.

| Step | 수행할 실험 |
|---|---|
| 01-1 | Alice와 Bob의 비밀번호로 보호된 RSA 3072비트 키 생성 |
| 01-2 | 서명·인증용 Primary Key와 RSA Encryption Subkey 확인 |
| 01-3 | Public Keyring과 Secret Keyring의 목록과 역할 비교 |
| 01-4 | 공개키만 Export하고 다른 키링에 Import |
| 01-5 | 이름, 이메일, Key ID, 전체 Fingerprint 비교 |
| 01-6 | 별도 신뢰 경로의 전체 지문과 비교한 뒤 정상 수신자 키를 로컬 인증 |
| 01-7 | 개인키 Passphrase 보호와 자동 생성된 Revocation Certificate의 위치 확인 |

`primary_fingerprints()`는 주키의 전체 지문만 순서대로 반환하고 서브키 지문을
제외해야 합니다. 공개키 파일에 들어 있는 UID나 파일과 함께 전달된 지문만으로
독립적인 신원 확인을 대체하지 마세요. 자동 검사에서는 독립적으로 준비한
기준 지문을 비교 대상으로 제공합니다. 개인키나 비밀번호 자체를 출력할
필요 없이 보호 설정과 공개 메타데이터를 확인하세요.

참고할 GnuPG 기능: `--full-generate-key`, `--list-keys`, `--list-secret-keys`,
`--fingerprint`, `--armor --export`, `--import`, `--show-keys`.

**아래 명령은 course가 아닌 초기화한 Alice·Bob 역할 터미널에서 실행합니다.**
먼저 `printenv LAB05_ACTOR`가 해당 탭에서 `alice` 또는 `bob`을 출력하는지
확인하세요. 출력이 없거나 역할이 다르면 [접속 안내](../README.md#role-terminals)를 확인합니다.

```console
printenv LAB05_ACTOR
```

역할이 맞으면 다음 공개 메타데이터를 관찰하세요.

```console
python3 -m labs.lab05.actor gpg -- --list-keys
python3 -m labs.lab05.actor gpg -- --list-secret-keys
python3 -m labs.lab05.actor gpg -- --list-sigs
python3 -m labs.lab05.actor gpg -- --fingerprint
python3 -m labs.lab05.actor gpg -- --with-subkey-fingerprint --list-keys
gpgconf --list-dirs homedir
```

확인한 전체 지문을 대상으로 `--quick-lsign-key` 기능을 사용하면 로컬 인증을
생성할 수 있습니다. 정상 자동 검사에서는 제공된 준비 도구가 독립적인 기준과
지문을 대조한 뒤 이 로컬 인증을 격리된 송신자 키링에 준비합니다. Part07을
미리 완성할 필요는 없으며, Part07에서 로컬·배포 가능 인증을 직접 비교합니다.

## 예상 관찰

주키·서브키는 각각 RSA 3072비트의 별도 지문을 가지며 용도는 [SC]·[E]로 구분됩니다. 바인딩 서명과 공개키만 포함한 Export를 확인하고, 전체 지문 비교 후 로컬 인증한 키가 정상 전달에 사용되는지 관찰합니다.

## Checkpoint Questions

1. Primary Key와 Encryption Subkey의 용도와 지문은 어떻게 다른가요?
2. 올바른 이메일·Key ID·Fingerprint가 각각 무엇을 증명하나요? 신뢰할 별도 채널이 필요한 이유는 무엇인가요?
3. 개인키 Passphrase와 Revocation Certificate는 서로 어떤 문제에 대응하나요?
4. v4 지문의 SHA-1, Long Key ID, 메시지 서명의 SHA-256을 구분하고 로컬 인증이 추가하는 기록을 설명하세요.

## 정리와 초기화

같은 Part 검사 명령을 다시 실행하면 새 관찰 경로를 사용합니다. 이전 산출물과
현재 실행의 산출물을 구별하고 원본 참여자 키링에 임의로 폐기·Ownertrust를
반영하지 마세요. 수동 실험에서 바꾼 신뢰 상태를 자동 검사에 재사용하지 않습니다.
키 만료·컨테이너 재생성 후에는 [공통 안내](../README.md)의 새 작업 공간 준비
절차를 따르세요. 개인키·비밀번호·원시 세션 키는 제출하지 않습니다.
