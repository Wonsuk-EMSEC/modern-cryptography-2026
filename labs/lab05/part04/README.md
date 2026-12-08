# Part04: Digital Signature

**한국어** | [English](../../../en/labs/lab05/part04/README.md)

[Lab05 공통 안내](../README.md) · [제출 보고서](../REPORT_TEMPLATE.md)

## 강의자료와의 연결

[#6_Crypto Application_Email Encryption.pdf](../%236_Crypto%20Application_Email%20Encryption.pdf)의 **실제 PDF 페이지**를 기준으로 합니다.
인쇄된 슬라이드 번호와 구분하세요. 관련 장표 제목은 다음과 같습니다.

- 34페이지: **Digital Signature in PGP**

## 준비와 수정할 파일

선행 구현: [Part01](../part01/README.md). 앞선 함수는 이 Part에서도 재사용합니다.

- [학생 코드: starter/signatures.py](starter/signatures.py)
- [검사 코드: tests/check.py](tests/check.py)
- [공통 GnuPG 도구](../common.py)와 [합성 입력](../data/)

모든 명령은 공통 안내의 환경 준비를 마친 **course 컨테이너의 `/workspace`**에서 실행합니다.
RSA 3072비트·AES-256·SHA-256의 호환성 설정과 공통 안내의 실습 범위를 따르세요.
제공된 실행 중 생성 자료만 사용하며 개인키·비밀번호·원시 세션 키를 저장소,
공유 폴더, 로그나 보고서에 남기지 않습니다.

## 실행과 검사

```console
cd /workspace
python3 -m labs.lab05.part04.tests.check
```

`python3 -m labs.lab05.check --part 4` 또는
`make -C labs/lab05 grade PART=4`로도 같은 Part를 검사할 수 있습니다.
다른 작업 공간을 준비했다면 검사에 `--workspace`로 같은 경로를 전달하세요.
TODO가 남아 있으면 실패하는 것이 정상입니다. 출력에 안내되는 공개 산출물과
실패 사례를 관찰하고, 아래 Checkpoint Questions 전체에 답하세요.

## 배경

Cryptographic Signature Validity는 해당 키와 메시지에 대한 서명 계산이
유효한지이고, Public Key Identity Validation은 그 키가 기대한 사람의 키인지에
대한 판단입니다. `Good signature`·UID·프로세스 종료 코드 중 하나만으로 두
판단을 모두 대신할 수 없습니다. `VALIDSIG`와 오류 상태를 함께 읽고 전체
서명 키 또는 연결된 주키 지문을 독립적인 기준과 비교합니다.

| Lab03 | Lab05 |
|---|---|
| RSA-PSS | RSASSA-PKCS1-v1_5 |
| 독립적인 암호학적 서명 | OpenPGP v4 Signature Packet(Tag 2) |

서명은 메시지·서명 메타데이터를 해시하고 정해진 인코딩을 검증하는 절차입니다.
단순히 “개인키로 해시를 암호화한다”는 설명으로 대체하지 마세요.
[RFC 8017 §8.2](https://www.rfc-editor.org/rfc/rfc8017.html#section-8.2)

## 실습 내용

**목표:** 서명 계산의 유효성과 서명자의 신뢰를 구별합니다.
`sign_detached`, `verified_signer`, `verify_pinned`를 구현하세요.
SHA-256 기반 바이너리 분리 서명을 생성하고 기계 판독용 상태와 프로세스
반환값을 함께 해석합니다. `verified_signer`는 유효한 단일 서명의 주키 전체
지문을 반환하고 실패·만료·폐기·모호한 결과는 `None`으로 처리합니다.

| Step | 수행할 실험 |
|---|---|
| 04-1 | Alice의 개인키로 합성 파일의 Detached Signature 생성 |
| 04-2 | Bob이 Alice의 공개키로 검증 |
| 04-3 | 원본 파일의 일부를 수정해 다시 검증 |
| 04-4 | 서명 파일을 수정해 다시 검증 |
| 04-5 | 같은 원본에 Eve가 별도 서명 생성 |
| 04-6 | Eve의 공개키에서는 서명이 유효하지만 서명자 지문이 다름을 확인 |
| 04-7 | 서명자 공개키가 없는 경우와 키는 있으나 신원 신뢰가 없는 경우 비교 |

`Good signature`라는 문구나 UID만으로 기대한 발신자를 수락하지 마세요.
알려지지 않은 신원 신뢰는 서명 계산 자체를 무효로 만들지는 않습니다.
반대로 검증 불가·변조된 서명은 고정한 지문이 있더라도 수락하지 않습니다.
`VALIDSIG`에 서명 서브키와 주키 지문이 함께 제공되는 경우를 구별하세요.

## 예상 관찰

원본과 정상 서명은 검증되고 메시지·서명 변조와 공개키 부재는 거부됩니다. 신원이 미확인인 공개키도 서명 계산은 검증할 수 있습니다. Eve 서명이 수학적으로 유효해도 Alice의 전체 지문과 다르면 Alice로 수락하지 않습니다.

## Checkpoint Questions

1. 정상·변조 메시지·변조 서명·Eve 서명의 결과와 실제 서명자를 비교하세요.
2. 공개키 부재와 공개키 신원 신뢰 미설정은 왜 다른 상태인가요?
3. 서명 유효성, 발신자 신원, 기밀성은 각각 어떤 검사가 필요한가요?
4. Lab03의 RSA-PSS와 OpenPGP의 RSASSA-PKCS1-v1_5·Signature Packet은 무엇이 다른가요?

## 정리와 초기화

같은 Part 검사 명령을 다시 실행하면 새 관찰 경로를 사용합니다. 이전 산출물과
현재 실행의 산출물을 구별하고 원본 참여자 키링에 임의로 폐기·Ownertrust를
반영하지 마세요. 수동 실험에서 바꾼 신뢰 상태를 자동 검사에 재사용하지 않습니다.
키 만료·컨테이너 재생성 후에는 [공통 안내](../README.md)의 새 작업 공간 준비
절차를 따르세요. 개인키·비밀번호·원시 세션 키는 제출하지 않습니다.
