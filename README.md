# Stage 3 Reference & MVP Structure (CRUD, Testing & GitHub)

**Course:** Software Engineering (901341) — Al al-Bayt University  
**College & Department:** Prince Al Hussein bin Abdullah College for IT — Computer Science Department  
**Instructor Account:** `dromali123-lang` (`https://github.com/dromali123-lang`)  
**Stage:** Stage 3 — Software Implementation and Testing (Week 3 | Weight: 7%)

---

## 1. Purpose & MVP Scope Boundaries
This repository provides a clean reference layout for **Stage 3 (Implementation and Testing — 7% weight)**. Teams must translate approved Stage 1 requirements (`FR-1` to `FR-5`, `NFR-1` to `NFR-5`) and Stage 2 designs (`3-Tier Architecture`, `ER Diagram`, and `UI Mockups`) into working core `CRUD` operations within a concise **MVP** scope:
- **Scope Limit:** **3–4 relational tables** and **4–5 core CRUD features** (`FR-1` to `FR-5`) without unnecessary complexity or out-of-scope expansion prior to Stage 4.
- **3-Tier Separation:** Keep Presentation (Tier-1), Business Logic (Tier-2), and Data/Database (Tier-3) cleanly organized.

### Five Core CRUD Workflows (`FR-1` to `FR-5`)
1. **Authentication & Roles (`FR-1`):** User/Admin sign-in verification and role-based access control.
2. **Browse & Search / Read (`FR-2`):** Query and display available records/resources accurately.
3. **Create (`FR-3`):** Create new records/transactions linked to users and resources with availability checks.
4. **Update / Cancel (`FR-4`):** Update existing records or cancel transactions with consistent state/balance updates.
5. **Manage & Reports / Admin (`FR-5`):** Admin record management and summary reports reflecting database state.

---

## 2. Reference Repository Structure
```text
se901341-stage3-mvp-template/
├── README.md
├── database/
│   └── schema.sql
├── src/
│   ├── auth/
│   │   └── login_sample.py
│   ├── catalog/
│   │   └── search_sample.py
│   ├── transactions/
│   │   └── crud_sample.py
│   └── admin/
│       └── reports_sample.py
└── tests/
    └── test_mvp_sample.py
