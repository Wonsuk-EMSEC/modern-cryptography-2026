# Part05: Sign and Encrypt

**한국어** | [English](../../../en/labs/lab05/part05/README.md)

[Lab05 공통 안내](../README.md) · [제출 보고서](../REPORT_TEMPLATE.md)

## 강의자료와의 연결

[#6_Crypto Application_Email Encryption.pdf](../%236_Crypto%20Application_Email%20Encryption.pdf)의 **실제 PDF 페이지**를 기준으로 합니다.
인쇄된 슬라이드 번호와 구분하세요. 관련 장표 제목은 다음과 같습니다.

- 35페이지: **OpenPGP Packet Structure**
- 36페이지: **Sign and Encrypt**

## 준비와 수정할 파일

선행 구현: [Part01](../part01/README.md) · [Part02](../part02/README.md) · [Part04](../part04/README.md). 앞선 함수는 이 Part에서도 재사용합니다.

- [학생 코드: starter/messages.py](starter/messages.py)
- [검사 코드: tests/check.py](tests/check.py)
- [공통 GnuPG 도구](../common.py)와 [합성 입력](../data/)

모든 명령은 공통 안내의 환경 준비를 마친 **course 컨테이너의 `/workspace`**에서 실행합니다.
RSA 3072비트·AES-256·SHA-256의 호환성 설정과 공통 안내의 실습 범위를 따르세요.
제공된 실행 중 생성 자료만 사용하며 개인키·비밀번호·원시 세션 키를 저장소,
공유 폴더, 로그나 보고서에 남기지 않습니다.

## 실행과 검사

```console
cd /workspace
python3 -m labs.lab05.part05.tests.check
```

`python3 -m labs.lab05.check --part 5` 또는
`make -C labs/lab05 grade PART=5`로도 같은 Part를 검사할 수 있습니다.
다른 작업 공간을 준비했다면 검사에 `--workspace`로 같은 경로를 전달하세요.
TODO가 남아 있으면 실패하는 것이 정상입니다. 출력에 안내되는 공개 산출물과
실패 사례를 관찰하고, 아래 Checkpoint Questions 전체에 답하세요.

## 배경

암호화는 수신자가 읽을 수 있도록 보호하지만 누구나 Bob의 공개키로 암호문을
만들 수 있습니다. 전자서명은 송신 키 검증을 제공하며 파일을 숨기지 않습니다.
Sign and Encrypt는 두 기능을 한 메시지에 결합합니다. 복호화 성공, 암호문 MDC
검증, 전자서명 검증, 기대한 송신자 지문 확인을 **네 가지 판정**으로 구분하세요.

```mermaid
flowchart LR
    file["파일"] --> sign["Alice 개인키로 서명"]
    sign --> encrypt["Bob에게 암호화"]
    encrypt --> decrypt["Bob이 복호화<br/>MDC 확인"]
    decrypt --> verify["서명 검증<br/>독립적으로 확인한 Alice 지문과 비교"]
    verify --> decision{"모두 성공?"}
    decision -->|예| accept["인증된 평문 저장"]
    decision -->|아니요| reject["거부 · 기존 출력 보존"]
```

메시지에는 PKESK(Tag 1)와 SEIPD(Tag 18)가 있고, SEIPD 내부의 주요 패킷은
One-Pass Signature(Tag 4) → Literal Data(Tag 11) → Signature(Tag 2) 순서입니다.
Signature Only 비교에는 [Part04](../part04/README.md)의 분리 서명도 사용합니다.
[RFC 4880 §§5.4, 11.3](https://www.rfc-editor.org/rfc/rfc4880.html#section-11.3)

## 실습 내용

**목표:** 기밀성·무결성·송신자 인증의 차이를 실험합니다. `sign_encrypt`와
`decrypt_verify`를 구현해 하나의 OpenPGP 메시지 안에서 실제로 서명하고
암호화하세요. 별도 서명 파일만 옆에 두는 방식으로 대체하지 않습니다.

| Step | 수행할 실험 |
|---|---|
| 05-1 | Alice가 Bob에게 암호화만 적용한 메시지 전달 |
| 05-2 | Eve도 Bob의 공개키로 다른 메시지를 암호화해 전달 |
| 05-3 | Bob이 두 메시지를 모두 복호화 |
| 05-4 | Alice가 서명과 암호화를 함께 적용해 전달 |
| 05-5 | Bob이 복호화 후 고정한 Alice 주키 지문으로 서명 검증 |
| 05-6 | Eve가 만든 메시지를 Alice가 보낸 것처럼 제시했을 때 비교 |
| 05-7 | 복호화 이후 인라인 서명 패킷의 실제 구조 관찰 |

압축을 끈 호환성 메시지의 외부에는 Tag 1과 Tag 18을 관찰하고, 암호화된
영역 안에서 One-Pass Signature(Tag 4), Literal Data(Tag 11),
Signature(Tag 2)를 확인하세요. `--sign --encrypt` 기능을 사용하며 기대하는
발신자는 수신 메시지 자체에서 가져오지 않고 별도 신뢰 기준으로 지정합니다.
복호화 성공과 송신자 수락 결과를 각각 기록하고, 검증 실패 평문을 인증된
입력으로 사용하지 마세요.

### 세 보호 방식과 네 판정 비교

Part04의 Signature Only 결과를 가져와 다음 표를 작성하세요. 암호화되지 않은
서명 파일의 복호화·MDC 항목은 N/A로 기록하고, 서명 유효성과 기대한 Alice
지문 일치는 별도 항목으로 유지합니다. 검사 산출물의 `decisions.csv`와 비교하세요.

| 방식 | 복호화 성공 | 암호문 무결성(MDC) | 서명 계산 유효성 | 기대한 송신자 지문 확인 |
|---|---|---|---|---|
| Encryption Only | 관찰 | 관찰 | 관찰/N/A | 관찰 |
| Signature Only | N/A | N/A | 관찰 | 관찰 |
| Sign and Encrypt | 관찰 | 관찰 | 관찰 | 관찰 |

## 예상 관찰

Encryption Only·Signature Only·Sign and Encrypt 각각에서 네 판정을 따로 기록합니다. 해당하지 않는 복호화·MDC 항목은 N/A로 구분합니다. Eve도 Bob에게 유효한 암호문을 만들 수 있고, Eve의 유효한 서명은 Alice의 신원을 충족하지 않습니다. 결합 메시지의 외부·내부 패킷을 실제로 확인합니다.

## Checkpoint Questions

1. Bob만 복호화할 수 있다는 사실로 Alice가 보냈다고 결론 내릴 수 있나요?
2. 인라인 서명 패킷은 암호화된 메시지의 어디에 있으며 언제 관찰할 수 있나요?
3. Eve가 자신의 키로 올바르게 서명한 메시지를 Alice의 것으로 수락하지 않으려면 무엇이 필요한가요?
4. 세 보호 방식에서 복호화·MDC·서명·송신자 지문 판정이 각각 무엇을 보장하며 어떤 항목이 N/A인가요?

## 정리와 초기화

같은 Part 검사 명령을 다시 실행하면 새 관찰 경로를 사용합니다. 이전 산출물과
현재 실행의 산출물을 구별하고 원본 참여자 키링에 임의로 폐기·Ownertrust를
반영하지 마세요. 수동 실험에서 바꾼 신뢰 상태를 자동 검사에 재사용하지 않습니다.
키 만료·컨테이너 재생성 후에는 [공통 안내](../README.md)의 새 작업 공간 준비
절차를 따르세요. 개인키·비밀번호·원시 세션 키는 제출하지 않습니다.
