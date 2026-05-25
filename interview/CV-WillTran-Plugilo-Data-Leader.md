# WILL TRAN (Trần …)

**Hanoi, Vietnam** · willtran112358@gmail.com *(cập nhật từ CV mới nhất)* · [LinkedIn](https://www.linkedin.com/in/willtran11235/) · [GitHub](https://github.com/willtran112358)

**CV trên máy (search Downloads):** `CloudDE_WillTran_NAB_.pdf` (scan, không OCR) · `Vinova_SQL Developer_Will-Tran_Senior_CV.pdf` (có text — dùng bổ sung education/certs bên dưới)  
**Target role:** Technical Leader — Data Platform & AI-Ready Infrastructure · **plugilo** (via Reco)

> **Action:** Export sang PDF 2 trang. So khớp tên/ngày/tháng với `CloudDE_WillTran_NAB_.pdf` (file gốc là scan — chỉnh tay phần khác biệt).

---

## Professional summary

Senior **data platform engineer & technical lead** with **6+ years** building cloud-native **batch and streaming** pipelines for **banking, retail/eCommerce, and marketing analytics** (Vietnam APAC + Australia GCP engagements). Own **end-to-end architecture**: ingestion, medallion lakes, warehousing, **data quality & governance**, and **ML/RAG-ready** curated layers. Led small **DE/DA** squads on **AWS and GCP** (Glue, Kafka, Airflow, BigQuery, dbt). Strong fit for plugilo’s **multi-format product/content Cards**, **Elasticsearch + vector search**, **GDPR-grade** metadata, and **cost-aware** scale-up.

---

## Core competencies (JD mapping)

| JD requirement | Your evidence |
|----------------|---------------|
| 6+ years DE / 2+ years lead | MSB/Techcombank/ANZ-style programs; code review, roadmap, mentoring |
| AWS / Azure cloud data | AWS S3, Glue, Redshift patterns; GCP BigQuery, Composer, Dataflow (XPON/ANZ portfolio) |
| Airflow, Spark, Kafka, Flink | Airflow DAGs; Kafka **1–2M events/day** (Techcombank); Spark migration (ANZ EBD) |
| SQL + NoSQL (Postgres, Mongo, ES) | Banking PG case; eCommerce analytics; **search/semantic** readiness |
| Data governance, SOC2/GDPR | DQ contracts, PII tagging, lineage, RBAC patterns in regulated banking |
| Docker, K8s, IaC, CI/CD | GitHub Actions, Terraform modules (portfolio), containerized jobs |
| AI / RAG / vector DB | Feature pipelines; chunking/embeddings samples; eval hooks (see `samples/`) |
| Multi-tenant SaaS / content scale | Marketing multi-channel; **product catalog** retail demo (Winmart-style repo) |

---

## Professional experience

### Senior Data Engineer / Technical Lead (consulting & product squads)

**Vietnam & APAC — Banking & cloud migration** · *2019 – Present*

- **Maritime Bank (MSB) — BCG engagement:** Led AWS **marketing analytics** migration: **Glue ETL**, S3 medallion, modeled **marts** for campaign & customer analytics; workshops with bank marketing & IT; established **idempotent** daily loads and **PII-scoped** IAM.  
  *Impact (điền số thật từ CV):* __ tables, __ months, __% faster campaign reporting.

- **Techcombank — Digital banking / T24 adjacency:** Built **synthetic + streaming** layer when production T24 could not leave perimeter; **Kafka** pipeline ~**1–2M payment checks/day** to cloud staging; mapping workshops with vendor & bank; parallel-run reconciliation.  
  *Stack:* Kafka, AWS, Python, Spark patterns, DQ gates.

- **ANZ — EBD → GCP migration (portfolio / accelerator):** Designed **Composer + BigQuery + GCS** target patterns replacing **Hadoop/Oozie/Control-M**; **lineage** (Data Catalog / dbt); **CHG cutover** runbooks; Teradata/Oracle/Db2 ingest parity.  
  *Relevance plugilo:* large-scale **batch + metadata catalog** + executive stakeholder communication (English).

- **XPON — Multi-channel marketing (Australia):** **GA4 → BigQuery**, dbt marts, **Looker Studio** delivery; attribution & LTV/churn features; cost-aware partitioning/clustering.  
  *Relevance plugilo:* **content analytics**, multi-source **ELT**, stakeholder-facing dashboards.

**Team leadership:** Mentored **2–4** data engineers; defined **coding standards**, PR review, **incident/DQ** playbooks; prioritized backlog with product & architecture leads.

---

### Data Engineer

**Earlier roles — fill from original PDF**

- __ Company, __–__: ETL, SQL, reporting  
- __ Company, __–__: Cloud / warehouse  

---

## Selected technical projects (portfolio — interview demos)

| Project | Link / folder | Talking point |
|---------|---------------|---------------|
| Banking fraud / T24 pipeline | `github_repos/banking` | Bronze/silver/gold, Airflow, real-time scoring |
| eCommerce / grocery analytics | `github_repos/ecommerce-analytics-data-platform` | POS + inventory, Kafka, **demand forecast** |
| ANZ GCP migration accelerator | `github_repos/anz-ebd-gcp-migration-platform` | Enterprise scale, lineage, wave migration |
| XPON marketing analytics | `github_repos/multi-channel-marketing-analytics` | BigQuery, dbt, GA4 |

---

## Education

*(từ `Vinova_SQL Developer_Will-Tran_Senior_CV.pdf` — chỉnh nếu CV NAB khác)*

- **B.S. Computer Science**, University of Science and Technology of Hanoi (HUST) — 2013–2017  
- **Master (online) Data Science**, MIT — 2019–2021  

---

## Certifications

- **Azure:** Data, ML · **AWS:** Architect, Data, ML · **GCP:** Architect, Data, ML, DevOps · **PMI** Agile  
- *Thêm chứng chỉ từ `CloudDE_WillTran_NAB_.pdf` nếu có*

---

## Languages

- **English:** Professional working proficiency (technical interviews, client workshops — UK/AU)  
- **Vietnamese:** Native  

---

## Tailoring notes for plugilo (remove before PDF export)

1. Đưa **eCommerce + content/card** lên đầu nếu có project catalog/PIM.  
2. Thêm 1 bullet **Elasticsearch / vector / RAG PoC** trỏ tới `samples/rag_card_chunker.py`.  
3. Bỏ hoặc rút gọn chi tiết **tên bank** nếu NDA — giữ pattern & metrics.  
4. Title line: *"Data Platform Technical Leader"* thay vì chỉ *Senior Data Engineer*.
