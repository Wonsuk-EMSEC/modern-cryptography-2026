# Part02: Hybrid Encryption and Packet Analysis

**한국어** | [English](../../../en/labs/lab05/part02/README.md)

[Lab05 공통 안내](../README.md) · [제출 보고서](../REPORT_TEMPLATE.md)

## 강의자료와의 연결

[#6_Crypto Application_Email Encryption.pdf](../%236_Crypto%20Application_Email%20Encryption.pdf)의 **실제 PDF 페이지**를 기준으로 합니다.
인쇄된 슬라이드 번호와 구분하세요. 관련 장표 제목은 다음과 같습니다.

- 32페이지: **Hybrid Encryption in PGP**
- 33페이지: **Hybrid Decryption in PGP**
- 35페이지: **OpenPGP Packet Structure**

## 준비와 수정할 파일

선행 구현: [Part01](../part01/README.md). 앞선 함수는 이 Part에서도 재사용합니다.

- [학생 코드: starter/encryption.py](starter/encryption.py)
- [검사 코드: tests/check.py](tests/check.py)
- [공통 GnuPG 도구](../common.py)와 [합성 입력](../data/)

모든 명령은 공통 안내의 환경 준비를 마친 **course 컨테이너의 `/workspace`**에서 실행합니다.
RSA 3072비트·AES-256·SHA-256의 호환성 설정과 공통 안내의 실습 범위를 따르세요.
제공된 실행 중 생성 자료만 사용하며 개인키·비밀번호·원시 세션 키를 저장소,
공유 폴더, 로그나 보고서에 남기지 않습니다.

## 실행과 검사

```console
cd /workspace
python3 -m labs.lab05.part02.tests.check
```

`python3 -m labs.lab05.check --part 2` 또는
`make -C labs/lab05 grade PART=2`로도 같은 Part를 검사할 수 있습니다.
다른 작업 공간을 준비했다면 검사에 `--workspace`로 같은 경로를 전달하세요.
TODO가 남아 있으면 실패하는 것이 정상입니다. 출력에 안내되는 공개 산출물과
실패 사례를 관찰하고, 아래 Checkpoint Questions 전체에 답하세요.

## 배경

파일은 무작위 AES-256 세션 키로 암호화하고, 그 세션 키를 수신자 RSA 공개키로
보호합니다. 이 호환성 실습에서 RSA 세션 키 전달은 **RSAES-PKCS1-v1_5**이며,
메시지 서명의 RSASSA-PKCS1-v1_5와 다른 용도·인코딩입니다.

```mermaid
flowchart LR
    file["원본 파일"] --> aes["AES-256 암호화"]
    key["무작위 세션 키 K"] --> aes
    key --> rsa["Bob의 RSA 공개키로 K 보호"]
    subgraph message["전달할 OpenPGP 메시지"]
        pkesk["PKESK · 보호된 세션 키"]
        seipd["SEIPD · 암호화된 파일"]
    end
    rsa --> pkesk
    aes --> seipd
```

키 버전과 패킷 버전은 다릅니다. 여기서는 v4 키, **PKESK v3(Tag 1)**,
**SEIPD v1(Tag 18)**을 실제 패킷에서 확인합니다. 외부 패킷과 복호화 이후의
Literal Data(Tag 11)를 구별하고 압축 패킷(Tag 8)이 없는지 확인하세요.
SEIPD v1은 OpenPGP CFB와 SHA-1 기반 MDC를 사용합니다. MDC는 HMAC이나
AEAD와 동일하지 않으며 **MDC 성공은 송신자 인증이 아닙니다**.
[RFC 4880 §§5.1, 5.13](https://www.rfc-editor.org/rfc/rfc4880.html#section-5.13)

이 형식을 얻기 위해 키 생성에도 `--rfc4880`과
`--default-preference-list 'AES256 SHA256 Uncompressed'`를 명시합니다.
확인 환경 2.4.4에서 기존 기본 AEAD 선호 키는 `--rfc4880`만으로 초안 Tag 20을
생성했습니다. 이는 RFC 9580의 SEIPD v2와 별개입니다. `--force-mdc`로
해결한다고 가정하지 말고, [Part01](../part01/README.md)의
새 키 생성 절차를 거쳐 실제 PKESK v3·SEIPD v1과 AES-256을 다시 관찰하세요.

SEIPD v2는 AEAD를 사용하는 현대 형식입니다. 여기서는 차이만 이론적으로
소개하고 구현·실험하지 않습니다. ASCII Armor는 Base64 기반 표현이므로
암호화 자체가 아닙니다. 하나의 Armor를 dearmor한 결과는 그 안의 같은
암호화 패킷을 복원합니다. [RFC 9580 §§5.13.2, 6](https://www.rfc-editor.org/rfc/rfc9580.html#section-5.13.2)

## 실습 내용

**목표:** 파일 데이터와 세션 키가 각각 어떻게 보호되는지 확인합니다.
`encrypt_file`, `decrypt_file`, `extract_session_key`,
`decrypt_with_session_key`를 구현하세요. AES256, 압축 비활성화, 지정한 수신자
전체 지문을 사용합니다. 수신자 목록이 비면 `ValueError`를 발생시키세요.

| Step | 수행할 실험 |
|---|---|
| 02-1 | Alice가 Bob에게 합성 파일 암호화 |
| 02-2 | Bob의 개인키로 복호화하고 원본 바이트와 비교 |
| 02-3 | Alice와 Eve의 키링에서 복호화가 실패하는지 확인 |
| 02-4 | 같은 파일을 두 번 암호화하고 암호문이 같은지 비교 |
| 02-5 | `--list-packets` 결과에서 외부·복호화 이후 내부 패킷 구별 |
| 02-6 | ASCII Armor와 Binary 형식을 비교하고 `--dearmor` 결과 확인 |
| 02-7 | Bob이 해당 메시지의 세션 키를 실행 중 추출 |
| 02-8 | 개인키가 없는 빈 키링에서 그 세션 키만으로 복호화 |
| 02-9 | 암호화 데이터 영역을 변조하고 무결성 검사 실패 확인 |

| Packet | Tag | 이 실습에서 관찰할 역할 |
|---|---|---|
| Public-Key Encrypted Session Key | 1 | 수신자 공개키로 보호한 세션 키 |
| Symmetrically Encrypted Integrity Protected Data | 18 | SEIPD v1 암호화 데이터와 무결성 보호 |
| Compressed Data | 8 | 압축을 사용할 때의 패킷; 이 실습은 압축 비활성화 |
| Literal Data | 11 | 복호화 이후의 파일 내용과 메타데이터 |

원시 세션 키는 비밀입니다. 추출과 세션 키 단독 복호화는 제공된 임시 자료에만
적용하고 키를 로그·파일·보고서에 남기지 마세요. 보고서에는 추출 성공, 키의
일치 여부와 복호화 결과만 적습니다. 독립적으로 암호화한 Binary 파일과 Armor
파일은 난수 때문에 바이트가 다를 수 있으므로, 변환 형식과 암호화 실행을
구분해 비교하세요. 실패한 복호화에서 생성된 출력을 정상 평문으로 사용하지
않습니다.

참고할 기능: `--encrypt`, `--decrypt`, `--list-packets`, `--dearmor`,
`--show-session-key`, `--override-session-key`.

## 예상 관찰

Bob은 원본을 복구하고 Alice·Eve는 실패합니다. 독립 암호화의 암호문·세션 키는 다르고, AES-256 세션 키의 알고리즘 식별자는 `9`, 키 길이는 32바이트(64자리 16진수)입니다. 빈 키링의 세션 키 단독 복호화가 성공해야 합니다. 태그뿐 아니라 PKESK v3·SEIPD v1과 압축 부재를 확인하고, 변조 시 종료 코드·상태가 실패를 나타내며 기존 정상 출력이 보존되는지 확인합니다.

## Checkpoint Questions

1. 동일 평문의 두 암호문이 달라지는 이유와 RSA·AES의 역할을 설명하세요.
2. 개인키 없는 환경에서 세션 키만으로 복호화한 결과가 의미하는 것은 무엇인가요?
3. Armor가 제공하는 기능과 SEIPD 무결성 보호가 제공하는 기능은 어떻게 다른가요?
4. MDC가 HMAC·AEAD·송신자 인증과 다른 점을 설명하고, 실패 시 임시 평문을 어떻게 처리했는지 기록하세요.

## 정리와 초기화

같은 Part 검사 명령을 다시 실행하면 새 관찰 경로를 사용합니다. 이전 산출물과
현재 실행의 산출물을 구별하고 원본 참여자 키링에 임의로 폐기·Ownertrust를
반영하지 마세요. 수동 실험에서 바꾼 신뢰 상태를 자동 검사에 재사용하지 않습니다.
키 만료·컨테이너 재생성 후에는 [공통 안내](../README.md)의 새 작업 공간 준비
절차를 따르세요. 개인키·비밀번호·원시 세션 키는 제출하지 않습니다.
