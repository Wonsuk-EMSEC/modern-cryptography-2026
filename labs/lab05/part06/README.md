# Part06: Public Key Substitution Attack

**한국어** | [English](../../../en/labs/lab05/part06/README.md)

[Lab05 공통 안내](../README.md) · [제출 보고서](../REPORT_TEMPLATE.md)

## 강의자료와의 연결

[#6_Crypto Application_Email Encryption.pdf](../%236_Crypto%20Application_Email%20Encryption.pdf)의 **실제 PDF 페이지**를 기준으로 합니다.
인쇄된 슬라이드 번호와 구분하세요. 관련 장표 제목은 다음과 같습니다.

- 38페이지: **Public Key Substitution Attack**

## 준비와 수정할 파일

선행 구현: [Part01](../part01/README.md) · [Part02](../part02/README.md) · [Part04](../part04/README.md) · [Part05](../part05/README.md). 앞선 함수는 이 Part에서도 재사용합니다.

- [학생 코드: starter/substitution.py](starter/substitution.py)
- [검사 코드: tests/check.py](tests/check.py)
- [공통 GnuPG 도구](../common.py)와 [합성 입력](../data/)

모든 명령은 공통 안내의 환경 준비를 마친 **course 컨테이너의 `/workspace`**에서 실행합니다.
RSA 3072비트·AES-256·SHA-256의 호환성 설정과 공통 안내의 실습 범위를 따르세요.
제공된 실행 중 생성 자료만 사용하며 개인키·비밀번호·원시 세션 키를 저장소,
공유 폴더, 로그나 보고서에 남기지 않습니다.

## 실행과 검사

```console
cd /workspace
python3 -m labs.lab05.part06.tests.check
```

`python3 -m labs.lab05.check --part 6` 또는
`make -C labs/lab05 grade PART=6`로도 같은 Part를 검사할 수 있습니다.
다른 작업 공간을 준비했다면 검사에 `--workspace`로 같은 경로를 전달하세요.
TODO가 남아 있으면 실패하는 것이 정상입니다. 출력에 안내되는 공개 산출물과
실패 사례를 관찰하고, 아래 Checkpoint Questions 전체에 답하세요.

## 배경

Eve의 위조 Bob 키는 UID가 같아도 전체 지문이 다른 독립적인 키입니다.
공격은 RSA나 AES를 깨는 대신 키와 신원 사이의 연결을 잘못 믿게 만듭니다.
공격에서만 신뢰 경고를 무시하는 조건을 명시합니다. 정상 전달은 지문 확인과
로컬 인증을 거쳐야 합니다. [GnuPG 키 인증](https://www.gnupg.org/documentation/manuals/gnupg/OpenPGP-Key-Management.html)

서명은 잘못 지정한 수신자가 읽은 평문의 기밀성을 복구하지 않습니다.
다만 Alice의 실제 키를 기준으로 검증하면 원문을 바꾼 기존 서명이나 Eve가
새로 만든 서명을 Alice의 인증된 메시지로 수락하지 않을 수 있습니다.

```mermaid
flowchart LR
    fake["Eve 공개키<br/>UID는 Bob과 같음"] -.->|Bob 키로 잘못 수락| alice["Alice"]
    alice -->|Eve 키로 암호화| eve["Eve<br/>복호화·열람·변조 가능"]
    eve -->|진짜 Bob 키로 재암호화| bob["Bob<br/>복호화 성공"]
```

그림은 신뢰 경고를 무시한 공격 조건입니다. 암호화 전에 Bob의 전체 지문을
별도 경로로 확인하면 첫 키 바꿔치기를 차단할 수 있습니다.

## 실습 내용

**목표:** 공개키와 사용자의 연결이 검증되지 않았을 때의 중간자 공격을
재현합니다. Eve의 키는 Bob과 UID가 같지만 주키 전체 지문이 다릅니다.
Part02·04·05의 함수와 지문 고정 정책을 재사용하고 `recipient_matches`를
구현하세요. 암호화 전에 별도 신뢰 경로의 **전체 주키 지문**이 후보 키링에
존재하는지 검사하고, 이후에도 바로 그 지문으로 수신자를 선택합니다.

| Step | 수행할 실험 |
|---|---|
| 06-1 | Bob과 동일한 이름·이메일의 UID를 가진 Eve 키 확인 |
| 06-2 | 정상 Bob 키와 Eve 키의 전체 지문 비교 |
| 06-3 | 별도 Alice 실습 키링에 Eve의 위조 공개키 전달 |
| 06-4 | 신뢰 경고·미확인 상태를 기록하고 이를 무시한 상황을 명시적으로 재현 |
| 06-5 | Alice가 위조 키에 암호화한 메시지를 Eve가 복호화 |
| 06-6 | Eve가 실제 Bob 공개키로 메시지를 재암호화해 전달 |
| 06-7 | Bob이 중계된 메시지를 복호화 |
| 06-8 | Alice의 실제 서명이 있는 원문을 그대로 중계한 경우와 내용을 변조한 경우 비교 |
| 06-9 | 별도 신뢰 경로에서 얻은 Bob 전체 지문과 비교해 키 교체 차단 |

신뢰 검사를 무시하는 옵션은 **Part06의 지정된 공격 재현 호출에서만** 사용하고
공통 래퍼의 기본 정책으로 설정하지 마세요. 실제 Bob에게 중계하는 정상 경로는
전체 지문 확인·로컬 인증을 거쳐 암호화합니다. Eve가 원문을 읽고 재암호화할 수
있다는 사실과 Alice의 유효한 새 서명을 만들 수 있다는 주장은 다릅니다.
Bob이 실제 Alice 키를 신뢰하는 상황에서 원문·서명을 그대로 전달한 경우와
메시지만 바꾼 경우의 검증 결과를 각각 기록하세요.
인라인 서명·암호화 메시지에서도 Eve가 잘못 지정된 수신자라면 내용을 읽을
수 있음을 확인하고, Eve의 새 서명이 Alice의 신원으로 수락되는지와 구별합니다.

## 예상 관찰

특정 공격 호출에서만 경고를 무시하면 Eve가 읽고 실제 Bob에게 재암호화할 수 있습니다. 정상 지문 확인·로컬 인증 경로는 키 교체를 차단합니다. Alice가 서명한 원문을 그대로 중계하면 기존 서명이 보존되지만, 변조하거나 Eve가 재서명한 메시지는 Alice로 수락되지 않습니다.

## Checkpoint Questions

1. 이 공격은 RSA·AES와 공개키 신원 연결 중 무엇을 이용하나요?
2. Bob이 정상 복호화한 사실만으로 중간에 Eve가 읽지 않았다고 보장할 수 있나요?
3. 지문 확인과 Alice의 전자서명은 이 공격에서 각각 어떤 부분을 막나요?

## 정리와 초기화

같은 Part 검사 명령을 다시 실행하면 새 관찰 경로를 사용합니다. 이전 산출물과
현재 실행의 산출물을 구별하고 원본 참여자 키링에 임의로 폐기·Ownertrust를
반영하지 마세요. 수동 실험에서 바꾼 신뢰 상태를 자동 검사에 재사용하지 않습니다.
키 만료·컨테이너 재생성 후에는 [공통 안내](../README.md)의 새 작업 공간 준비
절차를 따르세요. 개인키·비밀번호·원시 세션 키는 제출하지 않습니다.
