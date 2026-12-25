<img src="https://raw.githubusercontent.com/giridharreddygoddilla/giridharreddygoddilla/main/assets/profile-wave.svg" width="100%" alt="Giridhar Reddy Goddilla — Data Analyst | SQL, Power BI, Python and Excel">

<p align="center">
  <strong>Open to UK Data Analyst roles</strong> &nbsp; ✦ &nbsp; MSc Data Science · University of Hertfordshire
</p>

<p align="center">
  <a href="https://www.linkedin.com/in/giridharreddygoddilla"><img alt="LinkedIn" src="https://img.shields.io/badge/LinkedIn-096981?style=for-the-badge&logo=linkedin&logoColor=white"></a>
  <a href="mailto:giridharreddygoddilla@gmail.com"><img alt="Email me" src="https://img.shields.io/badge/Email%20me-15506B?style=for-the-badge&logo=gmail&logoColor=white"></a>
  <a href="https://github.com/giridharreddygoddilla/Customer-Shopping-Behaviour-Analysis/blob/main/sql/customer_behavior_sql_queries.sql"><img alt="SQL samples" src="https://img.shields.io/badge/SQL%20samples-0A716E?style=for-the-badge&logo=postgresql&logoColor=white"></a>
  <a href="#dashboard-gallery"><img alt="Dashboard gallery" src="https://img.shields.io/badge/Dashboard%20gallery-133B58?style=for-the-badge&logo=chartdotjs&logoColor=white"></a>
</p>

I’m Giridhar. I use SQL, Python and dashboards to explore questions about retail and supply chains. Which suppliers account for most sales? What makes repeat shoppers different? Where should a team look first when demand changes?

## ◈ Featured analysis

**`01` &nbsp; VENDOR PERFORMANCE** · Python / SQLite / Power BI

### [How concentrated are sales across suppliers?](https://github.com/giridharreddygoddilla/Vendor-Performance-Analysis)

**The top 10 vendor groups accounted for 64.99% of sales revenue.** I combined 15.6 million records from six datasets into 11,550 vendor–brand pairs using Python and SQLite. I grouped vendors by name to measure concentration, then used Power BI to compare sales, purchasing and inventory.

For a procurement team, I’d start by checking which high-revenue brands have few alternative suppliers. Revenue concentration alone can’t tell us how easily a supplier could be replaced.

[![Power BI dashboard comparing vendor sales, purchasing and inventory](https://raw.githubusercontent.com/giridharreddygoddilla/Vendor-Performance-Analysis/main/images/Vendor%20performance%20analytics%20dashboard.png)](https://github.com/giridharreddygoddilla/Vendor-Performance-Analysis)

---

**`02` &nbsp; CUSTOMER BEHAVIOUR** · PostgreSQL / Power BI

### [Are repeat shoppers more likely to subscribe?](https://github.com/giridharreddygoddilla/Customer-Shopping-Behaviour-Analysis)

Across 3,900 purchase records, **27.56%** of customers with more than five previous purchases were subscribers, compared with **22.41%** of other customers. That 5.15 percentage point gap makes repeat shoppers an interesting audience for a subscription offer test. It doesn’t establish whether subscribing leads to more purchases.

[Read the PostgreSQL queries](https://github.com/giridharreddygoddilla/Customer-Shopping-Behaviour-Analysis/blob/main/sql/customer_behavior_sql_queries.sql) · [View the Power BI dashboard](https://github.com/giridharreddygoddilla/Customer-Shopping-Behaviour-Analysis/blob/main/Power%20BI%20Dashboard/dashboard_view.png)

## Dashboard gallery

| [Customer shopping behaviour · Power BI](https://github.com/giridharreddygoddilla/Customer-Shopping-Behaviour-Analysis) | [Bank loan applications · Excel](https://github.com/giridharreddygoddilla/Bank_Loan_Analysis) |
| --- | --- |
| [![Customer spending, subscriptions and product categories](https://raw.githubusercontent.com/giridharreddygoddilla/Customer-Shopping-Behaviour-Analysis/main/Power%20BI%20Dashboard/dashboard_view.png)](https://github.com/giridharreddygoddilla/Customer-Shopping-Behaviour-Analysis/blob/main/Power%20BI%20Dashboard/dashboard_view.png) | [![Excel summary of loan applications, funding and repayments](https://raw.githubusercontent.com/giridharreddygoddilla/Bank_Loan_Analysis/main/Image/Summary_Dashboard.png)](https://github.com/giridharreddygoddilla/Bank_Loan_Analysis/blob/main/Image/Summary_Dashboard.png) |
| Clothing and accessories accounted for **76.6%** of recorded revenue. | Debt consolidation accounted for **18,214 of 38,576** applications (47.2%). |

## ◈ More projects

| Business question | Approach and finding |
| --- | --- |
| [Which months led retail sales?](https://github.com/giridharreddygoddilla/RetailPulse-Retail-Sales-Customer-Behaviour-Analytics-Using-PostgreSQL) | Cleaned 2,000 transactions to 1,987 usable records and used [PostgreSQL window functions](https://github.com/giridharreddygoddilla/RetailPulse-Retail-Sales-Customer-Behaviour-Analytics-Using-PostgreSQL/blob/main/SQL%20Analysis/retail_sales_analysis.sql) to rank months within each year. |
| [Which products need investigation?](https://github.com/giridharreddygoddilla/Anomaly-Detection-on-Sales-Transactions) | Grouped products by 52 weeks of sales using K-Means. Flagged **24 products** for review using the top 5% of distances from cluster centres. |
| [Did deep learning improve oil price forecasts?](https://github.com/giridharreddygoddilla/Time-Series-Modelling-Case-Study) | Compared four models on held-out data. A random walk with drift achieved **49.2% lower RMSE** than LSTM (15.02 vs 29.56). |
| [How do delivery times vary with ratings?](https://github.com/giridharreddygoddilla/Deliveroo-Metrics-Analysis) | Used Pandas and Seaborn to compare restaurants by rating. Higher-rated restaurants showed faster, more consistent delivery times. |
| [Do the highest-rated books get the most reviews?](https://github.com/giridharreddygoddilla/Amazon-Bestsellers-Analysis-with-PySpark) | Compared ratings and review counts with PySpark. The highest-rated books weren’t always the most reviewed. |
