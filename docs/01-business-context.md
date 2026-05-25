# Business context — plugilo / DCI smart content network

**Disclaimer:** Số liệu **công khai** từ DCI AG (cổ đông, EQS News) và ước tính thương mại (Prospeo/CB Insights). Không phải báo cáo nội bộ plugilo. Dùng cho **phỏng vấn & định hướng**, không phải tư vấn đầu tư.

**Cập nhật nguồn:** EQS 26.03.2025 (FY2024), EQS 24.03.2026 (FY2025), CB Insights/Green Valley (09.2025).

---

## 1. Công ty là gì?

| Khía cạnh | Thực tế |
|-----------|---------|
| **Legal / brand** | **plugilo** — nền tảng "smart content network"; **plugilo Inc.** (US affiliate, Tampa Bay FL) thuộc hệ **DCI Database for Commerce and Industry AG** (Đức, München `m:access`, ISIN DE000A11QU11) |
| **Sản phẩm lõi** | **Cards** — đơn vị nội dung chuẩn hóa (sản phẩm, bài viết, video, sự kiện); **Stacks** — bộ sưu tập; cập nhật **real-time** khi nối nguồn gốc |
| **B2B chính (hiện tại)** | Kênh **IT distribution** (OEM, distributor, reseller, publisher): đồng bộ **product data** manufacturer → dealer → end customer; **Prime Partnership** ~€450/tháng hoặc €4,860/năm |
| **B2C / mass market** | Bookmark, newsletter, thematic channels; **AI chatbot / product advisor** embed trên website (free widget → lead attribution) |
| **Đối tác nổi bật** | DCI media network, ChannelObserver, distributors (Littlebit, Api…), investor **Michael Urban** (ex-TD SYNNEX), **Green Valley** (đàm phán/đầu tư ~$10M @ $50M pre-money) |
| **VN hiring** | Reco tuyển **Data Leader** tại Hà Nội — hợp đồng **parent DE**, team kỹ thuật quốc tế, scale platform + AI |

---

## 1.1 Nhóm DCI — plugilo **và** Content Factory 1 (quan trọng)

plugilo **không đứng một mình**; nó là một nhánh trong **cùng tập đoàn** với **Content Factory 1 GmbH (CF1)** — đây là lý do trong báo cáo DCI luôn xuất hiện dòng *Finanzergebnis … Content Factory 1 GmbH*.

```mermaid
flowchart TB
    DCI["DCI AG — listed München<br/>ISIN DE000A11QU11"]
    CF1["Content Factory 1 GmbH<br/>100% Tochter · Đức"]
    PLU["plugilo Inc.<br/>100% · Delaware / US"]
    MED["DCI Medien<br/>email marketing ITK"]
    VN["Dev center Hanoi<br/>từ 2015"]

    DCI --> CF1
    DCI --> PLU
    DCI --> MED
    DCI -.-> VN

    CF1 -->|"Ergebnisabführungsvertrag<br/>chuyển lợi nhuận lên mẹ"| DCI
    CF1 -->|"Ops: thu thập & chuẩn hóa<br/>Produktdaten cho khách"| DATA["Product/content feeds"]
    PLU -->|"Tech: Cards, network, AI"| DATA
```

| Entity | Vai trò | Liên hệ plugilo |
|--------|---------|-----------------|
| **DCI AG** | Công ty mẹ niêm yết; hợp đồng bạn ký (Reco/JD) | Sở hữu 100% plugilo Inc. & CF1 |
| **Content Factory 1 GmbH** | **“Xưởng” nội dung/dữ liệu**: thu thập, nhập liệu, chuẩn hóa **Produktdaten** cho OEM/distributor (từng ~**€3.3M** doanh thu CF1 riêng năm 2021 — lớn hơn segment plugilo trên sổ mẹ) | **Cùng value chain**: CF1 làm **khối lượng & chất lượng dữ liệu đầu vào**; plugilo là **nền tảng phân phối + Card + AI** |
| **plugilo Inc.** | Platform, WAI/AI, patent; mở rộng US/global | Nơi JD “global AI-driven platform” nhắm tới |
| **Ergebnisabführungsvertrag** | CF1 **dồn kết quả kinh doanh** về DCI AG (thuế nhóm Đức) | FY2024 **+€369K**, FY2025 **+€385K** “Finanzergebnis” — **bù** EBITDA âm của mẹ (~€-52K / €-127K) |

**Cách hiểu cho phỏng vấn Data Leader:**

1. **CF1 ≈ data/content operations (people + process)** — feeds, DAM, campaign production, có thể outsource nhập liệu (gồm **Hanoi** trong narrative DCI).  
2. **plugilo ≈ product & data platform (software + network)** — Card schema, sync, search, RAG, analytics.  
3. **Dòng tiền thật** trên báo cáo mẹ: segment “plugilo/Sonstige” ~€700K **không** bao gồm toàn bộ doanh thu CF1; lợi nhuận vận hành plugilo có thể **âm**, group **hòa/lỗ EBT** nhờ **CF1** qua hợp đồng chuyển lợi nhuận.  
4. Role **Technical Leader tại Hà Nội** có thể phục vụ **cả pipeline CF1 → plugilo** (ingestion, QC, catalog), không chỉ app US.

**Lịch sử corporate (Wikipedia / dci.de):**

- **2016:** chuyển phát triển **plugilo + WAI** sang **plugilo Inc.** (Delaware).  
- **2018:** gộp mảng **Content & Data Services**, Webtradecenter, Romania dev vào **CF1 GmbH**.  
- **2026:** DCI **gộp báo cáo** segment plugilo + DCI Medien — minh bạch tài chính từng mảng giảm, nhưng **CF1 vẫn là mảnh ghép vận hành** dữ liệu sản phẩm.

**Câu nói an toàn (EN):**

> "plugilo is the distribution and AI platform; Content Factory 1 is the group’s operational arm for capturing and preparing product data — linked to the parent through a German profit-transfer agreement. As Data Leader I’d treat CF1 feeds and plugilo’s card graph as one lineage chain."

---

## 2. Business model (cách kiếm tiền)

```mermaid
%%{init: {'theme': 'base'}}%%
flowchart TB
    subgraph supply["Supply side — Brands / OEMs"]
        MFG["Manufacturers<br/>PIM / feeds / PDFs"]
        DIST["Distributors<br/>multi-format catalogs"]
    end

    subgraph platform["plugilo platform"]
        ING["AI ingestion + normalization"]
        CARD["Card graph<br/>versioned truth"]
        NET["Network + channels + newsletter"]
        AI["AI advisor / RAG / semantic search"]
    end

    subgraph demand["Demand side"]
        RES["Resellers / dealers"]
        MED["Publishers / influencers"]
        B2C["Professionals / end users"]
    end

    MFG --> ING --> CARD
    DIST --> ING
    CARD --> NET
    CARD --> AI
    NET --> RES
    NET --> MED
    AI --> B2C

    subgraph revenue["Revenue streams"]
        R1["Prime Partnership<br/>€450/mo flat"]
        R2["Campaign / DAM services"]
        R3["Future: API / seats / AI usage"]
        R4["Strategic investment $"]
    end

    NET --> R1
    ING --> R2
    AI --> R3
```

| Stream | Mô tả | Đặc điểm margin |
|--------|--------|-----------------|
| **Subscription B2B** | Prime Partnership, unlimited cards/templates, newsletter reach | Recurring, high gross margin nếu automate ingestion |
| **Agency-like services** | DCI/plugilo tạo campaign, DAM drag-drop | Biên thấp hơn, giữ khách enterprise |
| **Media / affiliate** | DCI Medien segment (tách báo cáo đến 2025) | Cross-sell với plugilo |
| **Platform / API (tương lai)** | Embed chatbot, lead tracking, multi-tenant SaaS | Cần **data platform** mạnh — đúng JD bạn |
| **Investment** | Green Valley, Michael Urban, MAP Group | Không phải revenue vận hành |

**Value proposition (sales language):** thay agency + rời rạc Excel/PDF bằng **một card truth** cập nhật xuyên kênh; tiết kiệm ~90% chi phí content (claim marketing DCI).

---

## 3. Revenue & profit — estimate “last year”

### 3.1 Số liệu **audited / disclosed** (DCI AG — năm tài chính calendar)

| Metric | FY2024 | FY2025 | Ghi chú |
|--------|--------|--------|---------|
| **DCI AG total revenue** | **€1.295M** | **€1.091M** | -15.8% YoY |
| **Segment plugilo / Sonstige revenue** | **€725K** | **€683K** | -5.8% YoY; từ 2026 **gộp segment**, không tách dòng |
| **Segment DCI Medien** | €570K | €408K | Suy giảm mạnh |
| **Total costs (DCI)** | €1.767M | €1.656M | Personal + Fremdleistungen tăng 2024 |
| **EBITDA (group, incl. Beteiligung)** | **€-52K** | **€-127K** | Vận hành hội đồng quản trị **lỗ EBITDA** |
| **EBT (group)** | **€0** | **€-59K** | 2024 hòa nhờ cơ cấu; 2025 lỗ trước thuế |
| **Finanzergebnis (Ergebnisabführung CF1)** | +€369K | +€385K | Lợi nhuận **Content Factory 1** chuyển lên DCI AG — bù EBITDA âm mẹ; **không** phải doanh thu plugilo |
| **Equity** | €5.588M | €5.529M | EQ ~95%, cash ~€1.5M → €1.46M |

**Quy đổi nhanh (FX ~1.08):** plugilo segment **~$0.78M revenue (2024)** và **~$0.74M (2025)**.

### 3.2 Ước tính thứ cấp (plugilo Inc. / US entity)

| Nguồn | Revenue | Employees | Valuation / funding |
|-------|---------|-----------|---------------------|
| Prospeo (2025) | **~$1.2M ARR** | 11–20 | ~$3.9M est. val.; "no funding" (conflict với CB) |
| CB Insights | — | — | **$11.12M total raised**; Green Valley **$10M** @ **$50M pre-money** (Sep 2025) |

**Kết luận profit:** Không có P&L riêng plugilo Inc. công khai. Theo DCI, **segment plugilo ~€700K doanh thu/năm**; **profitability at platform level** phụ thuộc phân bổ cost — group đang **đầu tư tăng cost (+19% FY24)** để scale AI/US. **Operating profit plugilo alone: likely negative to breakeven** trước khi tách Finanzergebnis group.

### 3.3 Sanity check từ pricing

- Prime **€450/mo** → **€5,400/năm**/khách  
- €725K / €5.4K ≈ **~134 paying Prime equivalents** (hoặc mix thấp hơn + dịch vụ project)  
- Mục tiêu "mass market" → cần **orders of magnitude** nhiều tenant/free users hơn → **data + AI cost** sẽ tăng → hire Data Leader hợp lý

---

## 4. Vì sao đang tuyển Data Leader (Hà Nội)?

| Driver | Chi tiết |
|--------|----------|
| **AI product advisor** | Chatbot, semantic search, RAG — cần **LLM-ready pipelines**, eval, vector store |
| **US / global scale** | plugilo Inc., Erik Sewell hire, Michael Urban GTM |
| **Investment 2025** | $50M valuation narrative → kỳ vọng tăng trưởng; cần **observability, governance, cost control** |
| **Compliance** | GDPR, SOC 2 — enterprise OEMs |
| **Multi-format ingestion** | PIM, PDF, APIs, distributor feeds → **medallion lake + catalog** |
| **Cost** | NET USD 3–4.7K ở VN = senior EU leadership với biên chi phí tốt |

---

## 5. Tiềm năng tăng trưởng 5 năm (2026–2031)

### Bull case (có thể đạt nếu mass-market + investment thực thi)

| Yếu tố | Tác động |
|--------|----------|
| IT channel dominance → **vertical SaaS** cho product content | ARR từ €700K → **€5–15M** (200–500 Prime + API) |
| **Free embed AI advisor** → viral B2B2C, lead data | Tăng MAU, upsell analytics |
| **M&A / strategic** (Green Valley, MAP) | Mở vertical ngoài ITK (retail, industrial) |
| **US entity** tách báo cáo / round tiếp | Valuation narrative $50M → $150M+ |

### Bear / base risks

| Rủi ro | Tác động |
|--------|----------|
| Revenue **flat/down** FY25 | Chứng minh chưa product-market fit ở mass market |
| **Small listed parent** (DCI ~€1M revenue) | Rủi ro tài chính, phụ thuộc related-party Finanzergebnis |
| **Competition** | PIM (Akeneo, Salsify), CMS, Google Merchant | |
| **AI commoditization** | Khác biệt = **verified card graph + distribution**, không chỉ LLM |
| Segment reporting **bị gộp 2026** | Khó theo dõi plugilo riêng — minh bạch giảm |

### Verdict (cho phỏng vấn)

| Horizon | Đánh giá |
|---------|----------|
| **1–2 năm** | **Cao** — hiring + investment + AI SKU → execution risk nhưng **nhu cầu data platform rõ** |
| **3–5 năm** | **Trung bình–cao** — nếu chứng minh được **network effect** (cards được share/embed) và **multi-vertical**; nếu không, có thể vẫn là **niche profitable B2B** ~€2–5M ARR |
| **Career fit** | Role **xây nền tảng từ giai đoạn scale-up** — impact lớn, báo cáo CTO, ownership end-to-end |

**Câu nói an toàn khi interviewer hỏi revenue:**  
> "Public filings through DCI AG show the plugilo segment around €700K annual revenue with group-level investment in AI and US expansion; I'd focus on how a modern data platform unlocks ARPU through AI advisor and multi-tenant analytics rather than quoting unofficial US estimates."

---

## 6. Competitive landscape (ngắn)

| Loại | Players | plugilo differentiation |
|------|---------|-------------------------|
| PIM / syndication | Akeneo, inRiver, Salsify | **Card** as portable, live object + **network** |
| DAM / CMS | Bynder, Contentful | **Commerce + distribution** trong IT channel |
| Bookmark / knowledge | Notion, Raindrop | **Verified B2B product truth**, không chỉ personal |
| AI search | Perplexity embed, generic RAG | **Source-linked cards**, GDPR analytics |

---

## 7. Implications cho Data Leader (link JD)

1. **Near-term:** ingestion scale, card versioning, Elasticsearch/Qdrant, **freshness SLOs**  
2. **Mid-term:** multi-tenant warehouse, **feature store** cho ranking/recommendation  
3. **Long-term:** **data monetization** (API usage metering), cross-border **GDPR** residency  
4. **Cost:** EU/US cloud + LLM inference → **FinOps** trong JD là bắt buộc, không nice-to-have  

---

## Sources

- [DCI corporate structure (Wikipedia DE)](https://de.wikipedia.org/wiki/DCI_Database_for_Commerce_and_Industry) — CF1, plugilo Inc., Wertübertragung 2016/2018  
- [DCI landing — group brands](https://dci.de/) — Content Factory 1 + plugilo Inc.  
- [CF1 Produktdaten expansion (DGAP 2021)](https://www.onvista.de/news/2021/12-17-dgap-news-dci-ag-dci-tochter-content-factory-1-gmbh-baut-das-geschaeft-zur-erfassung-und-aufbereitung-von-produktdaten-weiter-sehr-erfolgreich-aus-deutsch-10-311248)  
- [DCI Geschäftszahlen 2024 (EQS)](https://www.eqs-news.com/news/media/dci-database-for-commerce-and-industry-ag-veroffentlicht-geschaftszahlen-2024/0a9115e5-7234-40b2-91b4-2e65cf65563f)
- [DCI Geschäftszahlen 2025 (EQS)](https://www.eqs-news.com/news/media/dci-database-for-commerce-and-industry-ag-dci-ag-veroffentlicht-geschaftszahlen-2025/8b04e0d9-22dd-46fe-adec-bad3b7d00638_de)
- [Prime Partnership pricing](https://dci.de/prime-partnership/)
- [plugilo.com product](https://www.plugilo.com)
- [Green Valley investment (CB Insights / EQS Sep 2025)](https://www.eqs-news.com/news/corporate/strategic-investment-in-plugilo-inc-by-green-valley-investments-ltd-uk/13628280-3803-4b35-9185-8539622da118_en)
