# Lab05 제출 보고서

**한국어** | [English](../../en/labs/lab05/REPORT_TEMPLATE.md)

완성한 소스와 이 보고서를 제출하세요. **각 Part README의 체크포인트 질문 전체에
실제 관찰 결과를 바탕으로 답합니다.** 아래 표·실행 증빙을 참조해 답해도 되며,
같은 설명을 반복해서 작성할 필요는 없습니다.
개인키·비밀번호·원시 세션 키·개인 키링은 제출하지 않습니다.

## 기본 정보

- 이름 / 학번:
- 제출 소스 파일(한 번에 첨부하고 여기에서만 목록 작성):
- GnuPG 버전 / 실행 방식(course 또는 역할별 컨테이너):
- 알고리즘·신뢰 옵션(실습 기본 설정 사용 여부, 변경했다면 변경 내용):
- 실행 증빙: Part01–08의 실행 명령과 주요 출력을 로그 하나로 첨부하거나,
  해당 Part에 연결하세요. PASS 문구만 제출하지 않습니다.

표에는 실제 측정값을 기록하세요. 생성된 CSV를 표로 붙여 넣거나 변환해도 됩니다.
동일한 값을 표와 별도 CSV로 중복 제출할 필요는 없습니다.

## Part01: Key Generation and Exchange

키 생성·공개키 교환 결과: 주키 전체 지문, 주키·서브키의 용도와 크기, 수신자 지문 확인 방법:

- 결과 해석 및 [Part01 README](part01/README.md)의 체크포인트 질문 전체 답변:

## Part02: Hybrid Encryption and Packet Analysis

주요 결과: 원본 복구, 비수신자·변조 거부, Binary·Armor 크기와 패킷 형식, 세션 키 단독 복호화 여부(키 값 제외):

- 결과 해석 및 [Part02 README](part02/README.md)의 체크포인트 질문 전체 답변:

## Part03: Multiple Recipients

`measurements.csv`를 참고해 아래 아홉 조건을 작성하세요. 모든 지정 수신자의 원본 복구와 같은 세션 키 확인 여부도 기록합니다:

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

- 결과 해석 및 [Part03 README](part03/README.md)의 체크포인트 질문 전체 답변:

## Part04: Digital Signature

정상 서명·메시지 변조·서명 변조·Eve 서명·공개키 부재의 결과 비교. 서명 유효성과 Alice로 수락하는 판단을 구분하세요:

- 결과 해석 및 [Part04 README](part04/README.md)의 체크포인트 질문 전체 답변:

## Part05: Sign and Encrypt

`decisions.csv`를 참고해 아래 여섯 조건을 비교하세요. 기대한 송신자는 Alice이며 해당하지 않는 검사는 N/A로 표시합니다.

| 송신자 | 방식 | 복호화 | MDC | 서명 유효 | Alice로 수락 |
|---|---|---|---|---|---|
| Alice | Encryption Only | | | | |
| Alice | Signature Only | N/A | N/A | | |
| Alice | Sign and Encrypt | | | | |
| Eve | Encryption Only | | | | |
| Eve | Signature Only | N/A | N/A | | |
| Eve | Sign and Encrypt | | | | |

- 결과 해석 및 [Part05 README](part05/README.md)의 체크포인트 질문 전체 답변:

## Part06: Public Key Substitution Attack

주요 결과: Eve의 도청·재암호화, 원문 중계와 변조 중계의 서명 검증, 독립적으로 확인한 Bob 지문을 이용한 키 교체 차단:

- 결과 해석 및 [Part06 README](part06/README.md)의 체크포인트 질문 전체 답변:

## Part07: Web of Trust

실험별 CSV 또는 `trust-results.csv`를 참고해 아래 13개 조건을 작성하세요. Validity는 원시 코드와 의미를 함께 기록합니다.

### Experiment A — Direct Certification

| Bob Ownertrust | Observed ownertrust value | Bob Validity code / meaning |
|---|---|---|
| Unknown | | |
| Never | | |
| Marginal | | |
| Full | | |

### Experiment B — Indirect Key Validation

| Bob Ownertrust | Observed ownertrust value | Bob Validity | Charlie Validity code / meaning |
|---|---|---|---|
| Unknown | | | |
| Never | | | |
| Marginal | | | |
| Full | | | |

### Experiment C — Three Marginal Introducers

| Valid marginal introducers | Target key / UID | Validity code / meaning |
|---|---|---|
| 1 | | |
| 2 | | |
| 3 | | |

### Experiment D — Multi-depth Certification Chain

| Bob Ownertrust | Charlie Ownertrust | Charlie Validity | Dave Validity code / meaning |
|---|---|---|---|
| Full | Unknown | | |
| Full | Full | | |

- 결과 해석 및 [Part07 README](part07/README.md)의 체크포인트 질문 전체 답변:

## Part08: Key Revocation and Forward Secrecy

유출 전·암호화 서브키 유출 후·폐기 후의 과거 메시지 복호화 결과와, 폐기 정보 갱신 여부에 따른 새 암호화 결과를 비교하세요. Bob 주키로 서명하려다 실패한 결과도 포함합니다:

- 결과 해석 및 [Part08 README](part08/README.md)의 체크포인트 질문 전체 답변:

## 진행 중 문제(해당하는 경우)

- Part / 실패하거나 확인하지 못한 항목:
- 원인과 수정 내용 또는 남은 문제:
