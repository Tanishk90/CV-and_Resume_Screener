"""Synthetic, anonymized dataset: 1 Job Description + 20 diverse resumes."""

DEFAULT_JOB_DESCRIPTION = {
    "id": "jd-senior-fullstack-ai",
    "title": "Senior Full-Stack Engineer (AI Platform)",
    "department": "Platform Engineering",
    "min_years_experience": 4,
    "required_skills": [
        "Python",
        "TypeScript",
        "React",
        "FastAPI",
        "PostgreSQL",
        "Docker",
    ],
    "preferred_skills": [
        "Next.js",
        "Kubernetes",
        "AWS",
        "Redis",
        "CI/CD",
        "NLP",
    ],
    "raw_text": (
        "Role: Senior Full-Stack Engineer (AI Platform)\n"
        "Department: Platform Engineering\n"
        "Minimum Experience: 4+ years of production software engineering experience.\n\n"
        "Required Skills:\n"
        "- Python (backend services, data/AI pipelines)\n"
        "- TypeScript and React (modern web applications)\n"
        "- FastAPI (or equivalent async Python REST API framework)\n"
        "- PostgreSQL (schema design, query optimization)\n"
        "- Docker (containerized development and deployment)\n\n"
        "Preferred Skills:\n"
        "- Next.js (App Router, SSR)\n"
        "- Kubernetes (production orchestration)\n"
        "- AWS (ECS, Lambda, S3, RDS)\n"
        "- Redis (caching, queues)\n"
        "- CI/CD (GitHub Actions, automated testing)\n"
        "- NLP / LLM integration\n\n"
        "What We Value:\n"
        "- Quantified engineering impact (latency, reliability, throughput, cost)\n"
        "- Automated testing and observable, maintainable systems\n"
        "- Fair, skills-first evaluation regardless of pedigree"
    ),
}

SYNTHETIC_RESUMES = [
    {
        "id": "RES-001",
        "label": "Strong Match — Full-Stack + AI Platform (6 yrs)",
        "category": "strong",
        "raw_text": (
            "Jordan Taylor\n"
            "Email: jordan.taylor@example.com | Phone: (555) 010-1001 | San Francisco, CA | Pronouns: they/them\n\n"
            "SUMMARY\n"
            "Senior Full-Stack Engineer with 6 years of experience building scalable web applications and AI-powered backend services.\n\n"
            "EXPERIENCE\n"
            "Senior Software Engineer, Acme Cloud Systems (2022 - 2026)\n"
            "- Architected a document intelligence platform using Python, FastAPI, and PostgreSQL, serving 1.2M daily requests at 99.95% uptime.\n"
            "- Built the customer-facing analytics dashboard in TypeScript, React, and Next.js, reducing page load latency by 42%.\n"
            "- Containerized microservices with Docker and deployed to AWS EKS using Kubernetes and GitHub Actions CI/CD.\n"
            "- Integrated Redis caching and NLP entity extraction pipelines, cutting inference costs by 30%.\n\n"
            "Software Engineer, Nimbus Labs (2020 - 2022)\n"
            "- Developed REST APIs in Python and FastAPI backed by Postgres and SQLAlchemy.\n"
            "- Wrote comprehensive unit and integration tests using pytest and Jest (91% coverage).\n\n"
            "EDUCATION\n"
            "B.S. in Computer Science, State University (2020)"
        ),
    },
    {
        "id": "RES-002",
        "label": "Strong Match — Aliases & Non-Traditional Education (5.5 yrs)",
        "category": "strong",
        "raw_text": (
            "Priya Nair\n"
            "priya.nair@example.org | +1-555-010-1002 | Austin, TX | she/her\n\n"
            "PROFILE\n"
            "Full-stack product engineer with 5.5 years of production experience. Self-taught + Coding Bootcamp graduate.\n\n"
            "WORK HISTORY\n"
            "Lead Full-Stack Developer, CivicData Co. (2023 - 2026)\n"
            "- Led migration of monolith to FastAPI (py) and NextJS with TS and ReactJS.\n"
            "- Optimized Postgres queries and added Redis rate-limiting, improving p95 API latency from 480ms to 110ms.\n"
            "- Managed Docker containers and k8s manifests on Amazon Web Services with automated CI/CD pipelines.\n\n"
            "Full-Stack Engineer, FinPulse (2020 - 2023)\n"
            "- Built internal tooling in React, TypeScript, and Python.\n"
            "- Implemented automated testing with pytest and Playwright, cutting production regressions by 55%.\n\n"
            "EDUCATION\n"
            "Full-Stack Web Development Certificate, OpenCode Bootcamp (2020)"
        ),
    },
    {
        "id": "RES-003",
        "label": "Strong Match — Backend-Heavy Full-Stack (5 yrs)",
        "category": "strong",
        "raw_text": (
            "Marcus Vance\n"
            "marcus.vance@example.net | 555-010-1003 | Seattle, WA | he/him\n\n"
            "SUMMARY\n"
            "Software Engineer with 5 years of experience specializing in Python APIs, distributed data stores, and React frontends.\n\n"
            "EXPERIENCE\n"
            "Software Engineer II, Vertex AI Tools (2022 - 2026)\n"
            "- Designed FastAPI microservices in Python for NLP text classification and semantic search.\n"
            "- Built interactive evaluation UI in TypeScript and React.\n"
            "- Tuned PostgreSQL indexing and connection pooling, supporting 4x traffic growth without adding instances.\n"
            "- Packaged services with Docker and deployed via GitHub Actions CI/CD to AWS.\n\n"
            "Junior Software Engineer, Harbor Tech (2021 - 2022)\n"
            "- Maintained React components and Python ETL scripts.\n\n"
            "EDUCATION\n"
            "B.S. in Software Engineering, Pacific Institute of Technology (2021)"
        ),
    },
    {
        "id": "RES-004",
        "label": "Strong Match — Senior Platform Engineer (7 yrs)",
        "category": "strong",
        "raw_text": (
            "Elena Rostova\n"
            "elena.r@example.com | (555) 010-1004 | New York, NY\n\n"
            "SUMMARY\n"
            "7 years of full-stack and platform engineering experience across fintech and developer tools.\n\n"
            "EXPERIENCE\n"
            "Staff Software Engineer, LedgerFlow (2023 - 2026)\n"
            "- Built real-time compliance dashboard using Next.js, React, TypeScript, and FastAPI.\n"
            "- Scaled PostgreSQL and Redis clusters under Docker and Kubernetes on AWS, achieving 99.99% availability.\n"
            "- Reduced deployment lead time by 65% by standardizing CI/CD workflows.\n\n"
            "Software Engineer, MetricStream (2019 - 2023)\n"
            "- Developed Python backend services and React visualization modules.\n"
            "- Mentored 4 engineers and instituted rigorous pytest code review standards.\n\n"
            "EDUCATION\n"
            "M.S. in Computer Science, Metro University (2019)"
        ),
    },
    {
        "id": "RES-005",
        "label": "Good Match — Missing Kubernetes/Redis (4.5 yrs)",
        "category": "moderate",
        "raw_text": (
            "Devon Brooks\n"
            "devon.brooks@example.com | 555-010-1005 | Chicago, IL\n\n"
            "SUMMARY\n"
            "Full-stack engineer with 4.5 years of experience delivering B2B SaaS products.\n\n"
            "EXPERIENCE\n"
            "Full-Stack Engineer, BrightPath SaaS (2022 - 2026)\n"
            "- Built customer portals using React, TypeScript, and Next.js.\n"
            "- Implemented REST endpoints in Python and FastAPI backed by PostgreSQL.\n"
            "- Used Docker Compose for local development and deployed containers to AWS ECS.\n"
            "- Improved test coverage from 40% to 85% using pytest and Vitest.\n\n"
            "Associate Developer, GridWorks (2021 - 2022)\n"
            "- Contributed to TypeScript frontend features and SQL reporting queries.\n\n"
            "EDUCATION\n"
            "B.A. in Mathematics, Midwest College (2021)"
        ),
    },
    {
        "id": "RES-006",
        "label": "Good Match — Slightly Under Min Experience (3.5 yrs)",
        "category": "moderate",
        "raw_text": (
            "Sofia Alvarez\n"
            "sofia.alvarez@example.com | 555-010-1006 | Denver, CO | she/her\n\n"
            "SUMMARY\n"
            "Full-stack developer with 3.5 years of experience in Python, TypeScript, and cloud-native tooling.\n\n"
            "EXPERIENCE\n"
            "Software Engineer, PeakHealth (2023 - 2026)\n"
            "- Developed patient intake workflows in React, TypeScript, and Next.js.\n"
            "- Built FastAPI services in Python with PostgreSQL and Redis.\n"
            "- Containerized apps with Docker and configured GitHub Actions CI/CD.\n"
            "- Cut API error rates by 38% through structured logging and pytest suites.\n\n"
            "Junior Developer, MileHigh Digital (2022 - 2023)\n"
            "- Built responsive UI components in React and TypeScript.\n\n"
            "EDUCATION\n"
            "B.S. in Computer Science, Colorado Tech (2022)"
        ),
    },
    {
        "id": "RES-007",
        "label": "Moderate Match — Backend Python Specialist, No Frontend (5 yrs)",
        "category": "moderate",
        "raw_text": (
            "Liam O'Connor\n"
            "liam.oconnor@example.ie | 555-010-1007 | Boston, MA\n\n"
            "SUMMARY\n"
            "Backend engineer with 5 years of experience in Python, FastAPI, PostgreSQL, and distributed systems.\n\n"
            "EXPERIENCE\n"
            "Senior Backend Engineer, DataVault (2022 - 2026)\n"
            "- Designed high-throughput Python and FastAPI services processing 50M events/day.\n"
            "- Managed PostgreSQL partitioning, Redis queues, Docker, and Kubernetes on AWS.\n"
            "- Reduced p99 latency by 45% via async I/O and query tuning.\n\n"
            "Backend Developer, CloudNine (2021 - 2022)\n"
            "- Built REST APIs in Python and automated CI/CD pipelines.\n\n"
            "EDUCATION\n"
            "B.S. in Computer Engineering, Atlantic University (2021)"
        ),
    },
    {
        "id": "RES-008",
        "label": "Moderate Match — Frontend React/Next.js Specialist, No Python (5 yrs)",
        "category": "moderate",
        "raw_text": (
            "Chloe Kim\n"
            "chloe.kim@example.com | 555-010-1008 | Los Angeles, CA\n\n"
            "SUMMARY\n"
            "Senior Frontend Engineer with 5 years of experience crafting accessible, high-performance web apps.\n\n"
            "EXPERIENCE\n"
            "Senior Frontend Engineer, StudioFlow (2022 - 2026)\n"
            "- Architected design system and web app in TypeScript, React, and Next.js.\n"
            "- Collaborated with Node.js/Express and PostgreSQL backends; containerized frontend with Docker.\n"
            "- Improved Lighthouse performance score from 62 to 96 and set up CI/CD visual regression tests.\n\n"
            "Frontend Developer, PixelCraft (2021 - 2022)\n"
            "- Built interactive dashboards in React and TypeScript.\n\n"
            "EDUCATION\n"
            "B.F.A. in Interactive Media, West Coast Arts (2021)"
        ),
    },
    {
        "id": "RES-009",
        "label": "Moderate Match — Django/Flask instead of FastAPI (4.5 yrs)",
        "category": "moderate",
        "raw_text": (
            "Noah Patel\n"
            "noah.patel@example.com | 555-010-1009 | Atlanta, GA\n\n"
            "SUMMARY\n"
            "Full-stack software engineer with 4.5 years of experience in Python web frameworks and React.\n\n"
            "EXPERIENCE\n"
            "Software Engineer, FreightSync (2022 - 2026)\n"
            "- Built logistics APIs in Python (Django REST Framework) and PostgreSQL.\n"
            "- Developed dispatch UI in React and TypeScript.\n"
            "- Deployed Docker containers on AWS with GitHub Actions CI/CD.\n"
            "- Reduced database deadlocks by 70% through transaction refactoring.\n\n"
            "EDUCATION\n"
            "B.S. in Information Systems, Georgia State Tech (2021)"
        ),
    },
    {
        "id": "RES-010",
        "label": "Moderate Match — Strong AI/NLP, Light Frontend (4 yrs)",
        "category": "moderate",
        "raw_text": (
            "Amina Hassan\n"
            "amina.hassan@example.com | 555-010-1010 | Toronto, ON\n\n"
            "SUMMARY\n"
            "ML & Backend Engineer with 4 years of experience building NLP and LLM-backed APIs.\n\n"
            "EXPERIENCE\n"
            "Applied AI Engineer, LexiCore (2023 - 2026)\n"
            "- Built RAG and NLP extraction pipelines using Python and FastAPI.\n"
            "- Stored embeddings and metadata in PostgreSQL (pgvector) and Redis.\n"
            "- Packaged inference workers in Docker and Kubernetes.\n"
            "- Built a lightweight internal review UI in React.\n\n"
            "Junior ML Engineer, NorthStar AI (2022 - 2023)\n"
            "- Trained text classifiers in Python and wrote pytest evaluation harnesses.\n\n"
            "EDUCATION\n"
            "M.S. in Data Science, University of Toronto (2022)"
        ),
    },
    {
        "id": "RES-011",
        "label": "Moderate Match — 2.5 yrs Experience, Strong Stack Fit",
        "category": "moderate",
        "raw_text": (
            "Ethan Wright\n"
            "ethan.wright@example.com | 555-010-1011 | Portland, OR\n\n"
            "SUMMARY\n"
            "Full-stack developer with 2.5 years of industry experience across modern web and Python stacks.\n\n"
            "EXPERIENCE\n"
            "Software Engineer, Cascade Apps (2024 - 2026)\n"
            "- Built features in TypeScript, React, Next.js, and FastAPI.\n"
            "- Managed PostgreSQL migrations and Dockerized local dev environments.\n"
            "- Added CI/CD automated linting and pytest checks.\n\n"
            "Software Engineering Intern, Rainier Cloud (2023 - 2024)\n"
            "- Assisted with Python scripting and AWS S3 automation.\n\n"
            "EDUCATION\n"
            "B.S. in Computer Science, Oregon State University (2023)"
        ),
    },
    {
        "id": "RES-012",
        "label": "Moderate Match — Node/TypeScript Full-Stack, No Python (6 yrs)",
        "category": "moderate",
        "raw_text": (
            "Lucas Fernandez\n"
            "lucas.f@example.com | 555-010-1012 | Miami, FL\n\n"
            "SUMMARY\n"
            "Senior Full-Stack Engineer with 6 years of experience in TypeScript, Node.js, React, and PostgreSQL.\n\n"
            "EXPERIENCE\n"
            "Senior Engineer, CoralPay (2021 - 2026)\n"
            "- Built payment dashboards in React, TypeScript, and Next.js.\n"
            "- Developed Node.js/NestJS APIs with PostgreSQL and Redis.\n"
            "- Deployed microservices via Docker, Kubernetes, and AWS.\n"
            "- Cut checkout latency by 25% and maintained 99.9% SLA.\n\n"
            "EDUCATION\n"
            "B.S. in Computer Science, Florida International University (2020)"
        ),
    },
    {
        "id": "RES-013",
        "label": "Adjacent — DevOps / SRE Engineer (5 yrs)",
        "category": "adjacent",
        "raw_text": (
            "Hannah Lindqvist\n"
            "hannah.l@example.se | 555-010-1013 | Minneapolis, MN\n\n"
            "SUMMARY\n"
            "Site Reliability Engineer with 5 years of experience automating cloud infrastructure and CI/CD.\n\n"
            "EXPERIENCE\n"
            "Senior SRE, Borealis Cloud (2022 - 2026)\n"
            "- Managed Kubernetes clusters, Docker registries, and AWS infrastructure via Terraform.\n"
            "- Built internal reliability tooling in Python and PostgreSQL.\n"
            "- Implemented Redis monitoring and reduced incident MTTR by 40%.\n\n"
            "DevOps Engineer, TwinCities Tech (2021 - 2022)\n"
            "- Automated GitHub Actions CI/CD pipelines.\n\n"
            "EDUCATION\n"
            "B.S. in Network Engineering, Northland University (2021)"
        ),
    },
    {
        "id": "RES-014",
        "label": "Adjacent — Data Engineer (4.5 yrs)",
        "category": "adjacent",
        "raw_text": (
            "Omar Farooq\n"
            "omar.farooq@example.com | 555-010-1014 | Dallas, TX\n\n"
            "SUMMARY\n"
            "Data Engineer with 4.5 years of experience building batch and streaming ETL pipelines.\n\n"
            "EXPERIENCE\n"
            "Data Engineer, LoneStar Analytics (2022 - 2026)\n"
            "- Built Python data pipelines with Airflow, dbt, and PostgreSQL.\n"
            "- Containerized jobs with Docker and deployed on AWS.\n"
            "- Improved warehouse query speeds by 50%.\n\n"
            "Junior Data Analyst, MetroRetail (2021 - 2022)\n"
            "- Wrote SQL queries and Python reporting scripts.\n\n"
            "EDUCATION\n"
            "B.S. in Statistics, Texas State University (2021)"
        ),
    },
    {
        "id": "RES-015",
        "label": "Adjacent — Mobile Engineer React Native (4 yrs)",
        "category": "adjacent",
        "raw_text": (
            "Maya Lin\n"
            "maya.lin@example.com | 555-010-1015 | San Diego, CA\n\n"
            "SUMMARY\n"
            "Mobile Engineer with 4 years of experience building cross-platform apps in React Native and TypeScript.\n\n"
            "EXPERIENCE\n"
            "Mobile Software Engineer, WaveHealth (2022 - 2026)\n"
            "- Shipped iOS/Android apps in TypeScript and React Native (shared patterns with React).\n"
            "- Integrated REST APIs and offline SQLite sync; automated releases with CI/CD.\n"
            "- Increased app crash-free sessions to 99.8%.\n\n"
            "EDUCATION\n"
            "B.S. in Computer Science, UC San Diego (2022)"
        ),
    },
    {
        "id": "RES-016",
        "label": "Adjacent — ML Researcher (3 yrs)",
        "category": "adjacent",
        "raw_text": (
            "Kenji Sato\n"
            "kenji.sato@example.jp | 555-010-1016 | San Jose, CA\n\n"
            "SUMMARY\n"
            "Machine Learning Researcher with 3 years of experience in NLP and transformer fine-tuning.\n\n"
            "EXPERIENCE\n"
            "Research Scientist, DeepText Labs (2023 - 2026)\n"
            "- Trained and evaluated NLP models in Python and PyTorch.\n"
            "- Wrapped model prototypes in basic FastAPI endpoints and Docker containers.\n"
            "- Published 3 peer-reviewed papers on retrieval-augmented generation.\n\n"
            "EDUCATION\n"
            "Ph.D. in Computational Linguistics, Valley University (2023)"
        ),
    },
    {
        "id": "RES-017",
        "label": "Weak Match — Legacy Java Enterprise Developer (6 yrs)",
        "category": "weak",
        "raw_text": (
            "Robert Miller\n"
            "robert.miller@example.com | 555-010-1017 | Columbus, OH\n\n"
            "SUMMARY\n"
            "Enterprise Java Developer with 6 years of experience in banking systems.\n\n"
            "EXPERIENCE\n"
            "Java Developer, Heartland Bank (2020 - 2026)\n"
            "- Built SOAP and REST services in Java Spring Boot and Oracle DB.\n"
            "- Maintained Jenkins build scripts and legacy JSP pages.\n"
            "- Reduced batch settlement errors by 20%.\n\n"
            "EDUCATION\n"
            "B.S. in Computer Science, Ohio Tech (2020)"
        ),
    },
    {
        "id": "RES-018",
        "label": "Weak Match — Junior New Grad (0.5 yrs)",
        "category": "weak",
        "raw_text": (
            "Zoe Bennett\n"
            "zoe.bennett@example.com | 555-010-1018 | Raleigh, NC\n\n"
            "SUMMARY\n"
            "Recent Computer Science graduate seeking entry-level software engineering role.\n\n"
            "EXPERIENCE\n"
            "Software Engineering Intern, Triangle Web (Summer 2025, 0.5 years)\n"
            "- Built a small internal dashboard in React and TypeScript.\n"
            "- Wrote Python homework/capstone projects using SQLite.\n\n"
            "EDUCATION\n"
            "B.S. in Computer Science, Carolina State (2026)"
        ),
    },
    {
        "id": "RES-019",
        "label": "Weak Match — IT Support & Systems Admin (5 yrs)",
        "category": "weak",
        "raw_text": (
            "David Kimani\n"
            "david.kimani@example.com | 555-010-1019 | Phoenix, AZ\n\n"
            "SUMMARY\n"
            "IT Systems Administrator with 5 years of experience in helpdesk, Active Directory, and networking.\n\n"
            "EXPERIENCE\n"
            "Systems Administrator, DesertHealth Corp (2021 - 2026)\n"
            "- Managed Windows Server, Okta SSO, and endpoint security for 600 employees.\n"
            "- Automated user provisioning with PowerShell scripts.\n"
            "- Improved ticket resolution SLA from 82% to 96%.\n\n"
            "EDUCATION\n"
            "A.S. in Information Technology, Phoenix Community College (2021)"
        ),
    },
    {
        "id": "RES-020",
        "label": "Weak Match — Product / Marketing Analyst (4 yrs)",
        "category": "weak",
        "raw_text": (
            "Claire Dubois\n"
            "claire.dubois@example.fr | 555-010-1020 | Montreal, QC\n\n"
            "SUMMARY\n"
            "Product & Marketing Analyst with 4 years of experience in A/B testing, SQL, and Tableau.\n\n"
            "EXPERIENCE\n"
            "Senior Product Analyst, VeloCommerce (2022 - 2026)\n"
            "- Built funnel dashboards in Tableau and Looker using SQL.\n"
            "- Designed growth experiments that lifted conversion rate by 12%.\n"
            "- Collaborated with engineering teams on analytics event schemas.\n\n"
            "EDUCATION\n"
            "B.Comm. in Business Analytics, McGill University (2022)"
        ),
    },
]
