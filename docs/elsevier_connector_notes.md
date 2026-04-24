# Elsevier Connector Notes

## 环境变量

```bash
export ELSEVIER_API_KEY="..."
export ELSEVIER_INSTTOKEN="..."
```

`ELSEVIER_INSTTOKEN` 对应 Elsevier 的 institutional token。部分机构还要求在校园网或 VPN 环境中访问。

## CLI

```bash
reviewflow-elsevier check-config
reviewflow-elsevier scopus-search --query 'TITLE-ABS-KEY("solid-state battery")' --count 10 --out scopus.csv
reviewflow-elsevier scopus-abstract --type doi --id '10.xxxx/xxxxx' --out abstract.json
reviewflow-elsevier sciencedirect-search --query '"solid-state battery" AND interface' --count 10 --out sd.csv
reviewflow-elsevier sciencedirect-fulltext --doi '10.xxxx/xxxxx' --out fulltext.json
```

## 检索式提醒

Scopus 使用 Scopus 高级检索语法，例如：

```text
TITLE-ABS-KEY("all-solid-state battery" AND interface AND "machine learning")
```

ScienceDirect Search 使用 ScienceDirect 搜索语法，布尔词可用 `AND / OR / AND NOT`。

## 返回内容

`scopus-search` 和 `sciencedirect-search` 默认输出标准 CSV：

```text
source,title,authors,year,date,publication,doi,eid,scopus_id,pii,citedby_count,document_type,openaccess
```

原始 JSON 可用 `--raw-json` 保存。

## 注意

- ScienceDirect 全文能否获取取决于机构订阅和文章来源。
- 本项目不会绕过权限，也不保存真实 API key。
- 大规模 TDM 请遵守 Elsevier、机构和期刊的使用政策。
