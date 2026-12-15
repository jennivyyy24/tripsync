
# TripSync

**AI 기반 그룹 여행 일정 생성 및 합의 지원 웹 애플리케이션**

2026학년도 2학기 풀스택프로그래밍 기말 프로젝트

- 서비스 URL: https://tripsync-swart.vercel.app
- Backend API: https://tripsync-tg0n.onrender.com
- GitHub: https://github.com/jennivyyy24/tripsync

---

## 1. 프로젝트 소개

TripSync는 그룹 여행에서 발생하는 구성원 간의 선호도 차이, 예산 제약 및 의견 충돌을 해결하기 위한 AI 기반 여행 일정 생성 및 의사결정 지원 웹 애플리케이션이다.

구성원의 여행 선호도, 방문 희망 장소, 예산 및 투표 정보를 종합하여 여러 여행 일정안을 생성하고, 각 일정안에 대한 만족도와 공정성을 정량적으로 평가한다.

AI가 최종 결정을 대신하는 것이 아니라, 구성원들이 각 일정안의 장단점과 양보 및 타협 요소를 확인하고 합리적인 결정을 내릴 수 있도록 지원하는 것을 목표로 한다.

## 2. 개발 배경 및 목적

그룹 여행을 계획하는 과정에서는 다음과 같은 문제가 발생할 수 있다.

- 구성원마다 여행 목적과 선호하는 활동이 다름
- 개인별 예산 차이로 인한 일정 구성의 어려움
- 적극적으로 의견을 표현하는 구성원 중심의 의사결정
- 특정 구성원의 반복적인 양보
- 여러 장소와 일정안을 비교하는 과정에서 발생하는 시간적 부담

TripSync는 이러한 문제를 해결하기 위해 다음과 같은 목표를 설정하였다.

1. 구성원의 선호도와 예산을 체계적으로 수집한다.
2. 외부 장소 데이터를 활용하여 여행 후보 장소의 신뢰성을 높인다.
3. AI를 활용하여 서로 다른 전략의 여행 일정안을 생성한다.
4. 서버 기반 제약 조건 검증을 통해 일정안의 유효성을 확인한다.
5. 만족도, 공정성 및 필수 방문지 충족률을 정량적으로 평가한다.
6. 구성원들이 평가 결과를 바탕으로 최종 일정안을 선택할 수 있도록 지원한다.

## 3. 주요 기능

| 기능 | 설명 |
| --- | --- |
| 사용자 인증 | 회원가입, 로그인 및 JWT 기반 인증 |
| 여행 그룹 관리 | 여행 생성, 초대 코드를 통한 그룹 참여 |
| 개인 선호도 설정 | 개인별 예산, 관심사, 여행 스타일 및 추가 요구사항 설정 |
| 장소 검색 | Geoapify API를 활용한 외부 장소 검색 |
| 장소 검증 | 외부 장소 정보 조회 및 검증 여부 표시 |
| 장소 직접 추가 | 외부 검색 결과에 없는 장소를 직접 등록 |
| 투표 시스템 | 찬성, 반대, 필수 방문 투표 |
| 그룹 분석 | 공통 선호도, 의견 충돌 및 예산 제약 분석 |
| AI 일정 생성 | 구성원 정보를 반영한 복수의 여행 일정안 생성 |
| 일정 검증 및 수정 | 제약 조건 검증 및 오류 발생 시 반복 수정 |
| 정량적 평가 | 만족도, 공정성, 예산 준수 여부 및 필수 방문지 충족률 계산 |
| 양보 및 타협 분석 | 일정안별 포함·제외 장소와 구성원 간 트레이드오프 분석 |
| 일정 비교 및 선택 | 여러 일정안을 비교하고 최종 일정 선택 |

## 4. 기술 스택

| 구분 | 사용 기술 |
| --- | --- |
| Frontend | React, Vite, Tailwind CSS |
| Routing | React Router |
| HTTP Client | Axios |
| Backend | Python, Flask |
| Authentication | Flask-JWT-Extended, Werkzeug |
| Database | PostgreSQL, Neon |
| Database Driver | Psycopg |
| LLM | Anthropic Claude Haiku 4.5 |
| AI Framework | LangChain, LangGraph |
| Data Validation | Pydantic |
| External Places API | Geoapify API |
| Evaluation | NumPy, Pandas, Matplotlib |
| Frontend Deployment | Vercel |
| Backend Deployment | Render, Gunicorn |
| Version Control | Git, GitHub |

## 5. 시스템 아키텍처

```mermaid
flowchart TD
    U[사용자] --> F[React Frontend]
    F <-->|REST API / HTTPS| B[Flask Backend]

    B <--> D[(Neon PostgreSQL)]
    B <--> P[Geoapify API]
    B <--> G[LangGraph Workflow]
    G <--> L[Claude LLM]
    G --> V[일정 검증 및 정량적 평가]
    V --> G
```

시스템은 프론트엔드, 백엔드, 데이터베이스 및 AI 처리 모듈로 구성된다.

- 프론트엔드는 사용자 인터페이스 및 사용자 입력을 처리한다.
- 백엔드는 인증, 데이터 관리, 외부 API 연동 및 일정 검증을 담당한다.
- PostgreSQL은 사용자, 여행 그룹, 장소, 투표 및 일정 정보를 저장한다.
- Claude LLM은 그룹 정보 분석과 여행 일정안 생성 및 수정을 담당한다.
- LangGraph는 일정 생성, 검증, 수정 및 결과 확정 과정을 관리한다.

LLM의 생성 결과를 그대로 사용하는 대신 서버에서 제약 조건과 평가 지표를 독립적으로 계산하여 결과의 신뢰성을 높이도록 설계하였다.

## 6. AI 기반 일정 생성 워크플로우

### 6.1 일정 생성 전략

TripSync는 다음 세 가지 전략을 기반으로 여행 일정안을 생성한다.

| 전략 | 설명 |
| --- | --- |
| Balanced | 구성원 간 만족도와 예산의 균형을 고려한 일정안 |
| Budget-focused | 개인별 예산 제약 및 비용 절감을 우선적으로 고려한 일정안 |
| Must-visit-focused | 구성원의 필수 방문 요구사항을 우선적으로 고려한 일정안 |

각 전략은 일정 생성 방향을 제시하며, 해당 목적에 대한 수학적 최적해를 보장하지는 않는다.

### 6.2 LangGraph 기반 워크플로우

```mermaid
flowchart TD
    A[그룹 정보 수집] --> B[그룹 선호도 및 제약 조건 분석]
    B --> C[여행 일정안 생성]
    C --> D[일정 검증 및 정량적 평가]
    D --> E{모든 일정안이 유효한가?}

    E -->|Yes| H[유효한 일정안 확정]
    E -->|No| F{수정 횟수 제한 도달?}

    F -->|No| G[검증 결과 기반 일정 수정]
    G --> D
    F -->|Yes| H

    H --> I{유효한 일정안 존재?}
    I -->|Yes| J[양보 및 타협 분석]
    J --> K[결과 저장 및 사용자 제공]
    I -->|No| L[생성 실패 처리]
```

일정 생성 과정에서 다음과 같은 제약 조건을 검증한다.

- 여행 기간 및 날짜 구성의 유효성
- 등록된 후보 장소 사용 여부
- 동일 장소의 중복 방문 여부
- 활동 시간의 유효성 및 중복 여부
- 구성원별 예산 준수 여부

검증에 실패한 경우 오류 정보를 LLM에 전달하여 일정안을 수정한다.

무한 반복을 방지하기 위해 최대 수정 횟수를 2회로 제한하였으며, 수정 과정이 종료된 후 유효한 일정안만 저장 대상으로 사용한다.

### 6.3 역할 분리

| 구성 요소 | 역할 |
| --- | --- |
| LLM | 그룹 정보 해석, 일정 생성 및 수정 |
| LangGraph | 워크플로우 관리 및 조건부 반복 처리 |
| Backend | 제약 조건 검증, 정량적 평가 및 데이터 저장 |
| 사용자 | 일정안 비교 및 최종 의사결정 |

## 7. 프로젝트 디렉토리 구조

```text
tripsync/
├── backend/
│   ├── routes/
│   ├── services/
│   ├── schemas/
│   ├── prompts/
│   ├── workflows/
│   ├── app.py
│   ├── db.py
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── api/
│   │   └── components/
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.js
│   ├── vercel.json
│   └── .env.example
│
├── evaluation/
│   ├── figures/
│   ├── generate_figures.py
│   ├── revision_comparison.csv
│   ├── strategy_comparison.csv
│   ├── experiment_summary.md
│   ├── results_discussion.md
│   └── requirements.txt
│
├── docs/
│   ├── testing.md
│   └── system_limitations.md
│
├── .gitignore
└── README.md
```

위 구조는 주요 파일과 디렉토리를 중심으로 나타낸 것이다.

## 8. 설치 및 실행 방법

### 8.1 사전 준비

- Python 3.11
- Node.js 및 npm
- PostgreSQL 데이터베이스
- Anthropic API Key
- Geoapify API Key

저장소 접근 권한 및 외부 API 사용 권한이 필요하다.

### 8.2 프로젝트 다운로드

```bash
git clone https://github.com/jennivyyy24/tripsync.git
cd tripsync
```

### 8.3 Backend 설정

```bash
cd backend

python -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

cp .env.example .env
```

`.env` 파일에 필요한 환경 변수를 설정한다.

```env
DATABASE_URL=your_database_url
JWT_SECRET_KEY=your_jwt_secret
ANTHROPIC_API_KEY=your_anthropic_api_key
CLAUDE_MODEL=claude-haiku-4-5-20251001
GEOAPIFY_API_KEY=your_geoapify_api_key
CORS_ORIGINS=http://localhost:5173,http://localhost:4173
FLASK_DEBUG=false
PORT=5000
```


#### 데이터베이스 초기화

신규 PostgreSQL 데이터베이스를 생성한 후 `.env` 파일의
`DATABASE_URL`에 해당 데이터베이스의 연결 정보를 설정한다.

PostgreSQL CLI(psql)가 설치된 환경에서 backend 디렉토리를
기준으로 다음 명령어를 실행한다.

```bash
psql -W -h <host> -U <user> -d <database> -v ON_ERROR_STOP=1 -f schema.sql
```

현재 `schema.sql`에는 다음 8개의 테이블과 관련 제약 조건 및
인덱스가 포함되어 있다.

- users
- trips
- trip_members
- places
- proposals
- votes
- itineraries
- itinerary_items

`migrations/add_itinerary_fields.sql`은 기존 데이터베이스의
일정 관련 테이블을 확장하기 위한 마이그레이션 파일이다.

현재 `schema.sql`에는 해당 마이그레이션의 변경 사항이 이미
반영되어 있으므로 신규 설치 시 별도로 실행할 필요가 없다.

기존 운영 데이터베이스에 적용하기 전에는 반드시 데이터베이스
구조와 백업 여부를 확인해야 한다.


Backend 실행:

```bash
python app.py
```

Backend URL:

```text
http://127.0.0.1:5000
```

Health Check:

```text
http://127.0.0.1:5000/api/health
```

### 8.4 Frontend 설정

새로운 터미널에서 프로젝트 루트로 이동한 후 다음 명령어를 실행한다.

```bash
cd frontend

npm ci

cp .env.example .env
```

Frontend 환경 변수를 설정한다.

```env
VITE_API_URL=http://127.0.0.1:5000/api
```

Frontend 실행:

```bash
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

### 8.5 Production Build

```bash
npm run build
npm run preview
```

### 8.6 평가 그래프 생성

프로젝트 루트에서 다음 명령어를 실행한다.

```bash
pip install -r evaluation/requirements.txt

python evaluation/generate_figures.py
```

기존 실험 결과 CSV 파일을 기반으로 평가 그래프를 생성한다.

### 8.7 환경 변수 및 보안

실제 API Key, 데이터베이스 연결 정보 및 JWT Secret Key는 `.env` 파일에서 관리한다.

민감한 환경 변수는 GitHub 저장소에 포함하지 않으며, `.env.example` 파일을 통해 필요한 환경 변수의 구조만 제공한다.

Frontend에는 공개 가능한 Backend API URL만 설정한다.

## 9. 배포 환경

| 구성 요소 | 배포 환경 |
| --- | --- |
| Frontend | Vercel |
| Backend | Render |
| Database | Neon PostgreSQL |

### 서비스 접속

- Frontend: https://tripsync-swart.vercel.app
- Backend: https://tripsync-tg0n.onrender.com
- Health Check: https://tripsync-tg0n.onrender.com/api/health

### 배포 환경 검증

배포 환경에서 다음 기능의 정상 동작을 확인하였다.

- 사용자 로그인 및 인증
- 여행 생성 및 그룹 참여
- 개인 예산 및 선호도 저장
- 외부 장소 검색 및 검증
- 장소 제안 및 투표
- 기존 여행 일정안 조회
- 정량적 평가 결과 조회
- 양보 및 타협 분석 조회
- React Router 기반 페이지 이동 및 새로고침

### 배포 환경의 제한 사항

수업에서 제공된 Claude API Key의 사용 범위와 보안을 고려하여 배포 서버에는 해당 API Key를 등록하지 않았다.

따라서 실시간 AI 일정 생성은 로컬 환경에서 수행하며, 배포된 웹 애플리케이션에서는 기존에 생성 및 저장된 일정안과 평가 결과를 확인할 수 있다.

로컬 환경과 배포 환경은 동일한 Neon PostgreSQL 데이터베이스를 사용한다.

또한 무료 호스팅 환경의 특성상 일정 시간 동안 요청이 없을 경우 초기 응답이 지연될 수 있다.

## 10. 정량적 평가

### 10.1 평가 지표

| 평가 지표 | 설명 |
| --- | --- |
| Valid Alternative Rate | 전체 일정안 중 제약 조건을 충족한 일정안의 비율 |
| Budget Compliance Rate | 예산 제약을 충족한 일정안의 비율 |
| Average Satisfaction | 구성원별 만족도 점수의 평균 |
| Minimum Satisfaction | 구성원 중 가장 낮은 만족도 점수 |
| Fairness Score | 구성원별 만족도 편차를 기반으로 계산한 공정성 점수 |
| Must-visit Fulfillment | 필수 방문 투표 요구사항의 충족 비율 |
| Satisfaction Gap | 최고 만족도와 최저 만족도의 차이 |
| Scoring Coverage | 만족도 계산이 가능한 구성원의 비율 |

만족도 계산에는 다음과 같은 투표 가중치를 적용하였다.

| 투표 유형 | 가중치 |
| --- | ---: |
| 필수 방문 | +3 |
| 찬성 | +1 |
| 반대 | -2 |
| 미투표 | 0 |

개인별 만족도는 선택된 장소의 투표 가중치 합을 전체 긍정 투표 가중치 합으로 정규화하여 계산한다.

공정성 점수는 구성원별 만족도의 표준편차를 기반으로 계산한다.

이러한 지표는 실제 심리적 만족도를 직접 측정한 값이 아니라, 일정안 비교를 위한 휴리스틱 기반 평가 지표이다.

### 10.2 반복 수정 전후 비교

제약 조건을 위반한 초기 일정안에 대해 LangGraph 기반 수정 워크플로우를 적용하였다.

| 평가 지표 | 수정 전 | 수정 후 |
| --- | ---: | ---: |
| 유효한 일정안 비율 | 0.00% | 100.00% |
| 예산 준수율 | 66.67% | 100.00% |
| 검증 오류 수 | 7 | 0 |
| 경고 수 | 14 | 22 |
| 평균 만족도 | 67.56 | 61.01 |
| 평균 최저 만족도 | 61.90 | 44.05 |
| 평균 공정성 | 88.69 | 66.07 |
| 필수 방문지 충족률 | 76.19% | 71.43% |
| 평균 예상 비용 | 200,333원 | 174,333원 |

![제약 조건 준수율 비교](evaluation/figures/01_constraint_compliance.png)

![검증 오류 및 경고 비교](evaluation/figures/02_validation_issues.png)

![수정 전후 평가 지표 비교](evaluation/figures/03_revision_tradeoffs.png)

수정 과정에서 제약 조건 준수율이 향상되고 검증 오류가 제거되었다.

반면 평균 만족도와 공정성 점수가 감소하고 경고 수가 증가하였다. 이는 제약 조건 충족과 구성원 만족도 사이에 트레이드오프가 존재할 수 있음을 보여준다.

따라서 일정의 유효성과 만족도를 함께 고려한 평가가 필요하다.

### 10.3 일정 생성 전략별 비교

별도의 End-to-End 실험에서 세 가지 일정 생성 전략을 비교하였다.

| 평가 지표 | Balanced | Budget-focused | Must-visit-focused |
| --- | ---: | ---: | ---: |
| 개인별 예상 비용 | 96,000원 | 93,000원 | 96,000원 |
| 평균 만족도 | 72.73 | 54.55 | 72.73 |
| 최저 만족도 | 72.73 | 45.45 | 72.73 |
| 공정성 | 100.00 | 81.82 | 100.00 |
| 필수 방문지 충족률 | 66.67% | 50.00% | 66.67% |
| 만족도 차이 | 0.00 | 18.18 | 0.00 |

![전략별 비용 비교](evaluation/figures/04_strategy_cost.png)

![전략별 평가 결과 비교](evaluation/figures/05_strategy_performance.png)

![구성원별 만족도 비교](evaluation/figures/06_individual_satisfaction.png)

실험 결과, Budget-focused 일정안은 상대적으로 낮은 비용을 달성하였으나 만족도와 필수 방문지 충족률이 감소하였다.

Balanced와 Must-visit-focused 일정안은 동일한 장소 구성을 생성하여 평가 결과가 동일하게 나타났다. 이는 일정 생성 전략 간 다양성 확보가 향후 개선 과제임을 보여준다.

본 실험은 제한된 테스트 시나리오를 대상으로 수행되었으며, 모든 여행 그룹에서 동일한 결과가 나타남을 보장하지 않는다.

### 10.4 상세 실험 자료

- [실험 구성 및 정량적 평가 결과](evaluation/experiment_summary.md)
- [실험 결과 분석 및 논의](evaluation/results_discussion.md)
- [반복 수정 전후 비교 데이터](evaluation/revision_comparison.csv)
- [전략별 비교 데이터](evaluation/strategy_comparison.csv)

## 11. 테스트 및 검증

시스템의 기능 및 안정성을 확인하기 위해 다음과 같은 테스트를 수행하였다.

- 사용자 인증 및 접근 권한 테스트
- 여행 그룹 생성 및 참여 테스트
- 장소 제안 및 투표 테스트
- 외부 장소 API 연동 및 예외 처리 테스트
- 일정 제약 조건 검증 테스트
- 만족도 및 공정성 계산 테스트
- LangGraph 워크플로우 테스트
- AI 생성 실패 및 예외 처리 테스트
- 일정 저장 및 최종 일정 선택 테스트
- End-to-End 기능 테스트
- 배포 환경 통합 테스트

일부 예외 처리 테스트는 외부 API 호출을 모의 처리하여 수행하였다.

상세 테스트 내용은 다음 문서를 참고한다.

- [테스트 및 검증 문서](docs/testing.md)

## 12. 한계점 및 향후 개선 방향

### 12.1 현재 시스템의 한계점

- LLM이 생성한 일정안의 최적성을 보장하지 않는다.
- 서로 다른 일정 생성 전략이 유사한 결과를 생성할 수 있다.
- 외부 장소 API의 응답 상태 및 데이터 품질에 영향을 받는다.
- 예상 비용은 사용자 입력을 기반으로 하며 실제 가격과 차이가 있을 수 있다.
- 이동 시간, 장소 운영 시간 및 교통 경로를 직접 검증하지 않는다.
- 항공권, 숙박 및 일정에 등록되지 않은 비용은 예산 계산에 포함되지 않는다.
- 만족도와 공정성 점수는 실제 사용자 만족도를 직접 측정한 결과가 아니다.
- 구성원의 장기적인 양보 이력을 반영하지 않는다.
- 제한된 실험 시나리오로 인해 결과의 일반화에 한계가 있다.
- 배포 환경에서는 실시간 AI 일정 생성 기능을 제공하지 않는다.

### 12.2 향후 개선 방향

- 다목적 최적화 기반 일정 생성 및 수정
- 일정 생성 전략 간 다양성 확보
- 실제 장소 운영 시간 및 이동 경로 반영
- 외부 가격 데이터 연동
- 구성원별 양보 이력 관리
- 비동기 AI 일정 생성 및 작업 상태 관리
- API 사용량 제한 및 서비스 접근 제어 강화
- 다양한 여행 그룹과 목적지를 활용한 추가 실험
- 실제 사용자 평가를 통한 만족도 지표 개선

상세 내용은 다음 문서를 참고한다.

- [시스템 한계점 및 개선 방향](docs/system_limitations.md)

## 13. 참고 자료

- React: https://react.dev/
- Vite: https://vite.dev/
- Tailwind CSS: https://tailwindcss.com/
- Flask: https://flask.palletsprojects.com/
- PostgreSQL: https://www.postgresql.org/docs/
- Anthropic: https://docs.anthropic.com/
- LangChain 및 LangGraph: https://docs.langchain.com/
- Pydantic: https://docs.pydantic.dev/
- Geoapify: https://apidocs.geoapify.com/
- Neon: https://neon.com/docs/
- Render: https://render.com/docs
- Vercel: https://vercel.com/docs

## 14. 프로젝트 산출물

| 산출물 | 설명 |
|---|---|
| [요구사항 정의서](docs/requirements.md) | 기능적·비기능적 요구사항 및 시스템 제약사항 |
| [개발 설계서](docs/system_design.md) | 시스템 아키텍처, 데이터베이스 및 AI 처리 구조 |
| [테스트 문서](docs/testing.md) | 주요 기능 및 예외 처리 테스트 |
| [시스템 한계 및 개선 방향](docs/system_limitations.md) | 현재 시스템의 한계 및 향후 개선 방향 |
| [실험 개요](evaluation/experiment_summary.md) | 실험 목적, 조건 및 평가 방법 |
| [실험 결과 분석](evaluation/results_discussion.md) | 정량적 평가 결과 및 분석 |
| [데이터베이스 스키마](backend/schema.sql) | 데이터베이스 테이블 및 제약 조건 정의 |

---

## 결론

TripSync는 AI 기반 여행 일정 생성과 서버 기반 제약 조건 검증, 정량적 평가 및 사용자 중심 의사결정을 하나의 풀스택 웹 애플리케이션으로 통합한 프로젝트이다.

단순히 여행 일정을 자동으로 생성하는 것을 넘어, 구성원 간의 의견 차이와 예산 제약을 분석하고 각 일정안의 장단점 및 타협 요소를 제공함으로써 합리적인 그룹 의사결정을 지원하고자 하였다.

