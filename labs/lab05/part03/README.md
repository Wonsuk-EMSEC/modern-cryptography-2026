# Part03: Multiple Recipients

**한국어** | [English](../../../en/labs/lab05/part03/README.md)

[Lab05 공통 안내](../README.md) · [제출 보고서](../REPORT_TEMPLATE.md)

## 강의자료와의 연결

[#6_Crypto Application_Email Encryption.pdf](../%236_Crypto%20Application_Email%20Encryption.pdf)의 **실제 PDF 페이지**를 기준으로 합니다.
인쇄된 슬라이드 번호와 구분하세요. 관련 장표 제목은 다음과 같습니다.

- 37페이지: **Encryption for Multiple Recipients**

## 준비와 수정할 파일

선행 구현: [Part01](../part01/README.md) · [Part02](../part02/README.md). 앞선 함수는 이 Part에서도 재사용합니다.

- [학생 코드: starter/recipients.py](starter/recipients.py)
- [검사 코드: tests/check.py](tests/check.py)
- [공통 GnuPG 도구](../common.py)와 [합성 입력](../data/)

이 Part에는 새로운 TODO가 없습니다. [Part02 암호화 코드](../part02/starter/encryption.py)를 재사용하고, 다중 수신자 처리를 그 파일에서 완성하세요. `starter/recipients.py`는 해당 함수를 연결합니다.

모든 명령은 공통 안내의 환경 준비를 마친 **course 컨테이너의 `/workspace`**에서 실행합니다.
RSA 3072비트·AES-256·SHA-256의 호환성 설정과 공통 안내의 실습 범위를 따르세요.
제공된 실행 중 생성 자료만 사용하며 개인키·비밀번호·원시 세션 키를 저장소,
공유 폴더, 로그나 보고서에 남기지 않습니다.

## 실행과 검사

```console
cd /workspace
python3 -m labs.lab05.part03.tests.check
```

`python3 -m labs.lab05.check --part 3` 또는
`make -C labs/lab05 grade PART=3`로도 같은 Part를 검사할 수 있습니다.
다른 작업 공간을 준비했다면 검사에 `--workspace`로 같은 경로를 전달하세요.
TODO가 남아 있으면 실패하는 것이 정상입니다. 출력에 안내되는 공개 산출물과
실패 사례를 관찰하고, 아래 Checkpoint Questions 전체에 답하세요.

## 배경

수신자가 여러 명이어도 **한 암호문 안에서는 하나의 세션 키**로 파일 데이터를
암호화합니다. 그 키를 수신자마다 따로 공개키로 보호해 PKESK를 추가합니다.
37페이지 강의 그림의 K1·K2·K3·K4 표시는 서로 다른 세션 키가 아니라
**같은 세션 키를 수신자별로 보호한 결과**를 뜻합니다.
[RFC 4880 §5.1](https://www.rfc-editor.org/rfc/rfc4880.html#section-5.1)

```mermaid
flowchart LR
    key["같은 세션 키 K"] --> bob["Bob 공개키로 보호"]
    key --> charlie["Charlie 공개키로 보호"]
    key --> alice["Alice 공개키로 보호"]
    file["원본 파일"] --> aes["K로 한 번 암호화"]
    key --> aes
    subgraph message["수신자 3명 · 하나의 메시지"]
        b["Bob용 PKESK"]
        c["Charlie용 PKESK"]
        a["Alice용 PKESK"]
        data["SEIPD 1개"]
    end
    bob --> b
    charlie --> c
    alice --> a
    aes --> data
```

크기 비교에는 압축하지 않은 **Binary OpenPGP 메시지**를 사용해 Armor·압축의
영향을 제외합니다. 이론적인 고정 크기를 정답으로 가정하지 말고 실제
PKESK 수·SEIPD 수·암호문 바이트 수를 측정하세요.

## 실습 내용

**목표:** 수신자가 늘어날 때 변하는 부분과 하이브리드 암호화의 효율성을
측정합니다. Part02 함수를 다중 수신자 입력에 적용하세요.

| Step | 수행할 실험 |
|---|---|
| 03-1 | Charlie의 키 생성과 공개키 교환 |
| 03-2 | Bob 한 명에게 암호화 |
| 03-3 | Bob과 Charlie 두 명에게 암호화 |
| 03-4 | Alice·Bob·Charlie 세 명에게 암호화 |
| 03-5 | 각 구성의 지정된 모든 수신자가 동일한 파일을 복호화 |
| 03-6 | 같은 암호문에서 각 수신자가 추출한 세션 키의 일치 여부 비교 |
| 03-7 | 수신자 수별 PKESK·Encrypted Data 패킷 개수와 파일 크기 측정 |

압축을 끄고 **1 KiB, 1 MiB, 10 MiB**의 파일을 사용하세요. 각각 1024,
1,048,576, 10,485,760바이트입니다. 아래 표를 파일 크기마다 작성해 총 아홉
구성을 측정합니다. 원시 세션 키는 기록하지 않습니다. 같은 암호문 안의
수신자 간 비교와 별도 암호화 실행 간 비교를 구분하세요.

| Recipients | PKESK count | SEIPD count | Ciphertext size |
|---|---|---|---|
| Bob | 측정 | 측정 | 측정 |
| Bob, Charlie | 측정 | 측정 | 측정 |
| Alice, Bob, Charlie | 측정 | 측정 | 측정 |

검사의 `measurements.csv`와 패킷 기록을 바탕으로 표를 작성하고, 파일 크기가
커질 때 수신자 추가 비용이 전체 암호문에 미치는 비율을 설명하세요.

## 예상 관찰

각 수신자 수에 맞는 PKESK와 하나의 SEIPD를 관찰합니다. 한 암호문에서 모든 지정 수신자는 같은 세션 키와 원문을 복구하고 Eve는 실패합니다. 아홉 조건의 실제 바이트 수를 기록하며 고정된 암호문 크기를 가정하지 않습니다.

## Checkpoint Questions

1. 수신자 추가 시 파일 데이터와 세션 키 전달 부분은 각각 어떻게 달라지나요?
2. 한 암호문을 읽는 수신자들의 세션 키 비교와 별도 암호문 사이의 키 비교는 어떤 결과를 기대하나요?
3. 파일 크기와 수신자 수 중 어느 요인이 측정한 크기에 어떻게 영향을 주었나요?
4. 강의 그림 K1·K2를 서로 다른 AES 세션 키라고 읽으면 실험 결과와 어떻게 충돌하나요?

## 정리와 초기화

같은 Part 검사 명령을 다시 실행하면 새 관찰 경로를 사용합니다. 이전 산출물과
현재 실행의 산출물을 구별하고 원본 참여자 키링에 임의로 폐기·Ownertrust를
반영하지 마세요. 수동 실험에서 바꾼 신뢰 상태를 자동 검사에 재사용하지 않습니다.
키 만료·컨테이너 재생성 후에는 [공통 안내](../README.md)의 새 작업 공간 준비
절차를 따르세요. 개인키·비밀번호·원시 세션 키는 제출하지 않습니다.
