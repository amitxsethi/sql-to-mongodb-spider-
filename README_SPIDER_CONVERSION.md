# SQL to MongoDB Query Converter - Spider Dataset Conversion

This document describes how to convert SQL queries from the [Spider dataset](https://yale-lily.github.io/spider) to MongoDB queries using the sql-to-mongo-db-query-converter tool.

## 📊 Conversion Results Summary

| Metric | Count | Percentage |
|--------|-------|------------|
| **Total SQL Queries** | 1,034 | 100% |
| **✅ Successfully Converted** | 859 | 83.1% |
| **❌ Failed** | 175 | 16.9% |

### Supported SQL Features
- ✅ SELECT with WHERE, ORDER BY, LIMIT
- ✅ GROUP BY with aggregations (COUNT, SUM, AVG, MIN, MAX)
- ✅ HAVING clauses
- ✅ JOINs (translated to `$lookup`)
- ✅ DISTINCT queries
- ✅ BETWEEN, IN, LIKE operators
- ✅ Aliases and multiple table joins

### Unsupported SQL Features
- ❌ `NOT IN (SELECT...)` - Subqueries in NOT IN
- ❌ `EXCEPT` - Set difference operations
- ❌ `INTERSECT` - Set intersection operations
- ❌ `UNION` - Set union operations
- ❌ Correlated subqueries

## 📁 Files

| File | Description |
|------|-------------|
| `spider_dev_mongo.json` | Converted MongoDB queries from Spider dev.json (1034 queries) |
| `convert_spider_to_mongo.py` | Python script to run conversions |
| `target/sql-to-mongo-db-query-converter-1.24-SNAPSHOT-standalone.jar` | Standalone JAR with all dependencies |

## 🚀 Quick Start

### Prerequisites
- Java 17 or higher
- Python 3.6+

### Step 1: Build the JAR (if not already built)

```bash
# Set Java 17
export JAVA_HOME=/Library/Java/JavaVirtualMachines/jdk-17.jdk/Contents/Home

# Build the project
mvn clean install -Dspotbugs.skip=true -DskipITs
```

### Step 2: Convert a Single SQL Query

```bash
java -jar target/sql-to-mongo-db-query-converter-1.24-SNAPSHOT-standalone.jar \
  -sql "SELECT name, age FROM users WHERE status = 'active' ORDER BY age DESC"
```

**Output:**
```
******Mongo Query:*********

db.users.find({
  "status": "active"
} , {
  "_id": 0,
  "name": 1,
  "age": 1
}).sort({
  "age": -1
})
```

### Step 3: Convert Spider Dataset

```bash
# Convert all queries from Spider dev.json
python3 convert_spider_to_mongo.py \
  --input /path/to/spider/dev.json \
  --output spider_dev_mongo.json

# Convert with a limit (for testing)
python3 convert_spider_to_mongo.py \
  --input /path/to/spider/dev.json \
  --output spider_mongo_test.json \
  --limit 10
```

## 📋 Output Format

The output JSON file contains an array of objects with the following structure:

```json
{
  "id": 0,
  "db_id": "concert_singer",
  "question": "How many singers do we have?",
  "sql_query": "SELECT count(*) FROM singer",
  "mongo_query": "db.singer.count({})",
  "success": true,
  "error": ""
}
```

## 🔧 Command Reference

### JAR Command Options

```bash
java -jar sql-to-mongo-db-query-converter-1.24-SNAPSHOT-standalone.jar [options]

Options:
  -sql, --sql <query>       SQL query to convert
  -s, --sourceFile <file>   Read SQL from file
  -d, --destFile <file>     Write output to file (default: stdout)
  -i, --interactiveMode     Interactive mode
  -l, --loopMode            Loop mode for multiple queries
  -h, --host <host:port>    MongoDB host (to execute queries)
  -db, --database <name>    MongoDB database name
  -u, --username <user>     MongoDB username
  -p, --password <pass>     MongoDB password
```

### Python Script Options

```bash
python3 convert_spider_to_mongo.py [options]

Options:
  -i, --input <file>    Input Spider JSON file (required)
  -o, --output <file>   Output JSON file (default: mongo_queries.json)
  -l, --limit <n>       Limit number of queries to convert
```

## 📈 Sample Conversions

### Simple SELECT
```sql
SELECT name, country, age FROM singer ORDER BY age DESC
```
```javascript
db.singer.find({} , {
  "_id": 0,
  "name": 1,
  "country": 1,
  "age": 1
}).sort({
  "age": -1
})
```

### Aggregation with GROUP BY
```sql
SELECT category, COUNT(*) as total FROM products GROUP BY category
```
```javascript
db.products.aggregate([{
  "$group": {
    "_id": "$category",
    "total": {
      "$sum": 1
    }
  }
},{
  "$project": {
    "category": "$_id",
    "total": 1,
    "_id": 0
  }
}])
```

### JOIN Query
```sql
SELECT T1.Name, T2.Course FROM teacher AS T1 JOIN course AS T2 ON T1.id = T2.teacher_id
```
```javascript
db.teacher.aggregate([{
  "$lookup": {
    "from": "course",
    "localField": "id",
    "foreignField": "teacher_id",
    "as": "T2"
  }
},{
  "$unwind": "$T2"
},{
  "$project": {
    "_id": 0,
    "Name": 1,
    "T2.Course": 1
  }
}])
```

## 🔄 Re-running the Conversion

To regenerate the MongoDB queries:

```bash
cd /Users/amitsethi/Downloads/sql-to-mongo-db-query-converter-master

# Ensure Java 17 is set
export JAVA_HOME=/Library/Java/JavaVirtualMachines/jdk-17.jdk/Contents/Home

# Run conversion
python3 convert_spider_to_mongo.py \
  --input /Users/amitsethi/Downloads/gensql-main/benchmark/spider/dev.json \
  --output spider_dev_mongo.json
```

## 📝 License

This project is licensed under the Apache License 2.0 - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Original sql-to-mongo-db-query-converter by [Vincent Russell](https://github.com/vincentrussell/sql-to-mongo-db-query-converter)
- [Spider Dataset](https://yale-lily.github.io/spider) by Yale LILY Lab

