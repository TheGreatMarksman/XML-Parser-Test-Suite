# XML Parser Test Suite

A test suite that runs XML test cases through several parsers to find discrepancies between them.

## Parsers tested

| Parser | Language / Runtime | Version |
|--------|--------------------|---------|
| `minidom` | Python | 3.12 |
| `libxml2` | C | 2.9.14 |
| `xmldom` | JavaScript (Node.js) | 0.8.10 |

## How it works

Each parser parses every test case, then reports:

- the total number of **nodes**
- the total number of **attributes**

Differences in these counts between parsers point to differences in how they handle the same input.

## Getting started

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running

### Running the tests

First run (builds the images):

```bash
docker compose up --build
```

Subsequent runs:

```bash
docker compose up
```

Results are written to `data/results/`.

## Test cases

The test cases in `data/test_cases/` come from three sources:

- [libxml2 v2.9.14](https://github.com/GNOME/libxml2/tree/v2.9.14)
- [libexpat R_2_11_0](https://github.com/libexpat/libexpat/releases/tag/R_2_11_0)
- Cases written by hand

