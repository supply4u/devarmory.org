"""Page-specific reference content for the cURL and JSON/YAML converter landing pages.

Each page gets a worked example (same input, idiomatic output for that target),
a mapping table and target-specific pitfalls, so the pages are no longer
near-duplicates of each other.
"""

from seo_enrich import E, table, code, c

SAMPLE_CURL = """curl -X POST https://api.example.com/v1/orders \\
  -H 'Authorization: Bearer $TOKEN' \\
  -H 'Content-Type: application/json' \\
  -d '{"sku":"A-100","qty":2}'"""

# (flag, what it does) – rows of the mapping table; per-language column below.
CURL_FLAGS = [
    ("-X / --request", "set the HTTP method"),
    ("-H / --header", "add a request header"),
    ("-d / --data", "send a request body"),
    ("-u user:pass", "HTTP Basic auth"),
    ("-F name=@file", "multipart/form-data upload"),
    ("-k / --insecure", "skip TLS certificate checks"),
    ("-L / --location", "follow redirects"),
    ("-b / --cookie", "send cookies"),
    ("--compressed", "accept gzip/brotli responses"),
    ("-m / --max-time", "overall timeout"),
]

CURL_LANG_DATA = {
    "python": {
        "label": "Python requests",
        "install": "pip install requests",
        "example": '''import os
import requests

resp = requests.post(
    "https://api.example.com/v1/orders",
    headers={"Authorization": f"Bearer {os.environ['TOKEN']}"},
    json={"sku": "A-100", "qty": 2},
    timeout=10,
)
resp.raise_for_status()
print(resp.json())''',
        "flags": [
            "requests.post(...) / requests.request(\"PATCH\", ...)",
            "headers={\"X-Key\": \"value\"}",
            "json={...} for JSON, data=\"...\" for a raw string",
            "auth=(\"user\", \"pass\")",
            "files={\"name\": open(\"file\", \"rb\")}",
            "verify=False",
            "on by default (allow_redirects=True)",
            "cookies={\"session\": \"abc\"}",
            "automatic for gzip/deflate",
            "timeout=10",
        ],
        "pitfalls": [
            "requests has <strong>no default timeout</strong>: a hung server blocks forever unless you pass <code>timeout=</code>.",
            "<code>json=</code> serializes the dict and sets <code>Content-Type: application/json</code>; <code>data=</code> with a dict sends a form-encoded body instead.",
            "A 4xx/5xx response does not raise on its own; call <code>resp.raise_for_status()</code>.",
            "<code>$TOKEN</code> inside single quotes in the cURL command is sent literally; read secrets from the environment in code instead of pasting them.",
        ],
    },
    "fetch": {
        "label": "JavaScript fetch",
        "install": "Built into browsers, Node.js 18+, Deno and Bun",
        "example": '''const res = await fetch("https://api.example.com/v1/orders", {
  method: "POST",
  headers: {
    "Authorization": `Bearer ${process.env.TOKEN}`,
    "Content-Type": "application/json",
  },
  body: JSON.stringify({ sku: "A-100", qty: 2 }),
  signal: AbortSignal.timeout(10_000),
});
if (!res.ok) throw new Error(`HTTP ${res.status}`);
console.log(await res.json());''',
        "flags": [
            "method: \"POST\"",
            "headers: { \"X-Key\": \"value\" }",
            "body: JSON.stringify(obj) (you must stringify yourself)",
            "headers: { Authorization: \"Basic \" + btoa(\"user:pass\") }",
            "body: formData (a FormData object; don't set Content-Type)",
            "not possible in browsers; in Node use an undici Agent with rejectUnauthorized: false",
            "on by default (redirect: \"follow\")",
            "Cookie header in Node; credentials: \"include\" in browsers",
            "automatic",
            "signal: AbortSignal.timeout(10_000)",
        ],
        "pitfalls": [
            "<code>fetch</code> only rejects on network errors. A 404 or 500 still resolves, so check <code>res.ok</code> or <code>res.status</code>.",
            "In the browser the request is subject to CORS; a cURL command that works in the terminal can still be blocked by the browser.",
            "Browsers forbid setting the <code>Cookie</code> header from script; cookies are sent by the browser itself when <code>credentials</code> allows it.",
            "When the body is <code>FormData</code>, leave <code>Content-Type</code> unset so the runtime can add the multipart boundary.",
        ],
    },
    "node": {
        "label": "Node.js Axios",
        "install": "npm install axios",
        "example": '''import axios from "axios";

const { data } = await axios.post(
  "https://api.example.com/v1/orders",
  { sku: "A-100", qty: 2 },
  {
    headers: { Authorization: `Bearer ${process.env.TOKEN}` },
    timeout: 10_000,
  },
);
console.log(data);''',
        "flags": [
            "axios.post / axios.request({ method })",
            "headers: { \"X-Key\": \"value\" }",
            "data (objects are serialized to JSON for you)",
            "auth: { username, password }",
            "a FormData object as data",
            "httpsAgent: new https.Agent({ rejectUnauthorized: false })",
            "on by default in Node (maxRedirects)",
            "headers: { Cookie: \"session=abc\" }",
            "on by default in Node (decompress: true)",
            "timeout: 10_000 (milliseconds)",
        ],
        "pitfalls": [
            "Axios <strong>throws</strong> for any status outside 2xx (see <code>validateStatus</code>); read <code>err.response.status</code> in the catch block.",
            "The default <code>timeout</code> is 0, meaning no timeout at all.",
            "The parsed body is <code>response.data</code>, not the response itself.",
            "The top-level <code>await</code> above needs an ES module (<code>\"type\": \"module\"</code> or a <code>.mjs</code> file); in CommonJS wrap it in an async function.",
        ],
    },
    "go": {
        "label": "Go net/http",
        "install": "Standard library, nothing to install",
        "example": '''package main

import (
	"fmt"
	"io"
	"net/http"
	"os"
	"strings"
	"time"
)

func main() {
	body := strings.NewReader(`{"sku":"A-100","qty":2}`)
	req, err := http.NewRequest("POST", "https://api.example.com/v1/orders", body)
	if err != nil {
		panic(err)
	}
	req.Header.Set("Authorization", "Bearer "+os.Getenv("TOKEN"))
	req.Header.Set("Content-Type", "application/json")

	client := &http.Client{Timeout: 10 * time.Second}
	resp, err := client.Do(req)
	if err != nil {
		panic(err)
	}
	defer resp.Body.Close()

	out, err := io.ReadAll(resp.Body)
	if err != nil {
		panic(err)
	}
	fmt.Println(resp.StatusCode, string(out))
}''',
        "flags": [
            "http.NewRequest(\"POST\", url, body)",
            "req.Header.Set(\"X-Key\", \"value\")",
            "an io.Reader body, e.g. strings.NewReader(...)",
            "req.SetBasicAuth(\"user\", \"pass\")",
            "mime/multipart.Writer",
            "Transport with tls.Config{InsecureSkipVerify: true}",
            "on by default (up to 10); change with Client.CheckRedirect",
            "req.AddCookie(&http.Cookie{...})",
            "automatic gzip unless you set Accept-Encoding yourself",
            "http.Client{Timeout: 10 * time.Second}",
        ],
        "pitfalls": [
            "<code>http.DefaultClient</code> and <code>http.Get</code> have <strong>no timeout</strong>; build your own <code>http.Client</code>.",
            "Always <code>defer resp.Body.Close()</code>, or connections are not reused.",
            "A 4xx/5xx is not an <code>error</code>; check <code>resp.StatusCode</code>.",
            "If you set <code>Accept-Encoding: gzip</code> manually, Go stops decompressing for you.",
        ],
    },
    "rust": {
        "label": "Rust reqwest",
        "install": 'reqwest = { version = "0.12", features = ["json"] }\ntokio = { version = "1", features = ["full"] }\nserde_json = "1"',
        "example": '''use std::{env, time::Duration};

#[tokio::main]
async fn main() -> Result<(), reqwest::Error> {
    let token = env::var("TOKEN").unwrap_or_default();
    let client = reqwest::Client::builder()
        .timeout(Duration::from_secs(10))
        .build()?;

    let res = client
        .post("https://api.example.com/v1/orders")
        .bearer_auth(token)
        .json(&serde_json::json!({ "sku": "A-100", "qty": 2 }))
        .send()
        .await?
        .error_for_status()?;

    println!("{}", res.text().await?);
    Ok(())
}''',
        "flags": [
            "client.post(url) / client.request(Method::PATCH, url)",
            ".header(\"X-Key\", \"value\")",
            ".json(&value) (\"json\" feature) or .body(string)",
            ".basic_auth(\"user\", Some(\"pass\"))",
            ".multipart(form) (\"multipart\" feature)",
            "ClientBuilder::danger_accept_invalid_certs(true)",
            "on by default (up to 10); change with redirect::Policy",
            ".header(COOKIE, ...) or the \"cookies\" feature",
            "\"gzip\" / \"brotli\" crate features",
            "ClientBuilder::timeout(...)",
        ],
        "pitfalls": [
            "<code>.json()</code> only exists with the <code>json</code> feature enabled in Cargo.toml.",
            "A 4xx/5xx is a successful <code>send()</code>; call <code>.error_for_status()</code> to turn it into an error.",
            "Build one <code>Client</code> and reuse it; it holds the connection pool.",
            "The async client needs a runtime such as Tokio; use <code>reqwest::blocking</code> (\"blocking\" feature) for simple scripts.",
        ],
    },
    "php": {
        "label": "PHP cURL",
        "install": "The curl extension (enabled in most PHP builds)",
        "example": '''<?php
$ch = curl_init('https://api.example.com/v1/orders');
curl_setopt_array($ch, [
    CURLOPT_POST           => true,
    CURLOPT_HTTPHEADER     => [
        'Authorization: Bearer ' . getenv('TOKEN'),
        'Content-Type: application/json',
    ],
    CURLOPT_POSTFIELDS     => json_encode(['sku' => 'A-100', 'qty' => 2]),
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_TIMEOUT        => 10,
]);
$body = curl_exec($ch);
if ($body === false) {
    throw new RuntimeException(curl_error($ch));
}
$status = curl_getinfo($ch, CURLINFO_RESPONSE_CODE);
curl_close($ch);
echo $status, ' ', $body;''',
        "flags": [
            "CURLOPT_CUSTOMREQUEST => 'PATCH' (or CURLOPT_POST)",
            "CURLOPT_HTTPHEADER => ['X-Key: value']",
            "CURLOPT_POSTFIELDS => $string",
            "CURLOPT_USERPWD => 'user:pass'",
            "CURLOPT_POSTFIELDS => ['name' => new CURLFile($path)]",
            "CURLOPT_SSL_VERIFYPEER => false",
            "CURLOPT_FOLLOWLOCATION => true",
            "CURLOPT_COOKIE => 'session=abc'",
            "CURLOPT_ENCODING => '' (all supported encodings)",
            "CURLOPT_TIMEOUT => 10",
        ],
        "pitfalls": [
            "Without <code>CURLOPT_RETURNTRANSFER</code>, <code>curl_exec</code> prints the body and returns <code>true</code>.",
            "Passing an <em>array</em> to <code>CURLOPT_POSTFIELDS</code> sends multipart/form-data; use <code>http_build_query()</code> for a URL-encoded form or <code>json_encode()</code> for JSON.",
            "Redirects are <strong>not</strong> followed unless you set <code>CURLOPT_FOLLOWLOCATION</code>, exactly like the command-line <code>curl</code> without <code>-L</code>.",
            "<code>curl_exec</code> returns the body for a 404 or 500 too; check <code>CURLINFO_RESPONSE_CODE</code>.",
        ],
    },
}


def curl_extra(lang_key):
    d = CURL_LANG_DATA[lang_key]
    label = d["label"]
    rows = [[c(flag), E(what), c(target)] for (flag, what), target in zip(CURL_FLAGS, d["flags"])]
    pitfalls = "".join(f"<li>{p}</li>" for p in d["pitfalls"])
    return f"""
          <h3>Worked Example: the Same Request in {E(label)}</h3>
          <p>This cURL command posts a JSON order with a bearer token:</p>
          {code(SAMPLE_CURL)}
          <p>Here is the equivalent, idiomatic {E(label)} code, with a timeout and error check added:</p>
          {code(d["example"])}
          <p><strong>Setup:</strong></p>
          {code(d["install"])}
          <h3>cURL Flags and Their {E(label)} Equivalents</h3>
          {table(["cURL flag", "What it does", f"In {label}"], rows)}
          <h3>Common Mistakes When Porting cURL to {E(label)}</h3>
          <ul>{pitfalls}</ul>
    """


# ==============================================================================
# JSON / YAML converters
# ==============================================================================
SAMPLE_JSON = """{
  "id": 1042,
  "email": "ada@example.com",
  "isActive": true,
  "balance": 12.5,
  "tags": ["admin", "beta"],
  "address": { "city": "Austin", "zip": "78701" },
  "lastLogin": null
}"""

JSON_TARGETS = {
    "json-to-zod": {
        "label": "Zod",
        "output": '''import { z } from "zod";

export const AddressSchema = z.object({
  city: z.string(),
  zip: z.string(),
});

export const UserSchema = z.object({
  id: z.number().int(),
  email: z.string().email(),
  isActive: z.boolean(),
  balance: z.number(),
  tags: z.array(z.string()),
  address: AddressSchema,
  lastLogin: z.string().nullable(),
});

export type User = z.infer<typeof UserSchema>;

// Validate untrusted input
const result = UserSchema.safeParse(payload);
if (!result.success) console.error(result.error.issues);''',
        "map_headers": ["JSON value", "Zod schema"],
        "map": [
            ("42", "z.number().int()"),
            ("12.5", "z.number()"),
            ('"text"', "z.string()"),
            ('"ada@example.com"', "z.string().email()"),
            ('"2026-01-05T09:30:00Z"', "z.string().datetime() or z.coerce.date()"),
            ("true", "z.boolean()"),
            ("null", "z.null(), or .nullable() on the real type"),
            ('["a","b"]', "z.array(z.string())"),
            ("{ ... }", "z.object({ ... })"),
            ("key sometimes missing", ".optional()"),
        ],
        "pitfalls": [
            "One sample can't show which fields are nullable or optional. A <code>null</code> in the sample usually means <code>.nullable()</code> on the real type, as with <code>lastLogin</code> above.",
            "<code>z.object()</code> strips unknown keys by default. Use <code>.strict()</code> to reject them or <code>.passthrough()</code> to keep them.",
            "<code>parse()</code> throws a <code>ZodError</code>; <code>safeParse()</code> returns <code>{ success, data | error }</code> and is easier for request validation.",
            "Dates arrive as strings in JSON. <code>z.coerce.date()</code> turns them into <code>Date</code> objects; <code>z.string().datetime()</code> only checks the format.",
            "Zod 4 also offers top-level <code>z.email()</code> and <code>z.iso.datetime()</code>; the <code>z.string().email()</code> form above works in both Zod 3 and 4.",
        ],
    },
    "json-to-go": {
        "label": "Go structs",
        "output": '''type User struct {
	ID        int      `json:"id"`
	Email     string   `json:"email"`
	IsActive  bool     `json:"isActive"`
	Balance   float64  `json:"balance"`
	Tags      []string `json:"tags"`
	Address   Address  `json:"address"`
	LastLogin *string  `json:"lastLogin"`
}

type Address struct {
	City string `json:"city"`
	Zip  string `json:"zip"`
}

// Decode
var u User
if err := json.Unmarshal(data, &u); err != nil {
	return err
}''',
        "map_headers": ["JSON value", "Go type"],
        "map": [
            ("42", "int (int64 for large IDs)"),
            ("12.5", "float64"),
            ('"text"', "string"),
            ('"2026-01-05T09:30:00Z"', "time.Time (RFC 3339)"),
            ("true", "bool"),
            ("null", "pointer, e.g. *string"),
            ('["a","b"]', "[]string"),
            ("{ ... }", "named struct"),
            ("mixed / unknown", "any (map[string]any)"),
            ("key sometimes missing", "pointer or `json:\",omitempty\"`"),
        ],
        "pitfalls": [
            "Only exported (capitalized) fields are encoded or decoded; a field named <code>email</code> is silently ignored.",
            "Decoding a number into <code>any</code> gives a <code>float64</code>, which loses precision above 2<sup>53</sup>. Use a typed field, or <code>Decoder.UseNumber()</code>.",
            "A missing key and <code>null</code> both leave a pointer as <code>nil</code>; a non-pointer field just keeps its zero value, so you can't tell them apart.",
            "Unknown keys are ignored by default. Call <code>Decoder.DisallowUnknownFields()</code> to make them an error.",
        ],
    },
    "json-to-pydantic": {
        "label": "Pydantic v2",
        "output": '''from pydantic import BaseModel, ConfigDict, Field


class Address(BaseModel):
    city: str
    zip: str


class User(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: int
    email: str
    is_active: bool = Field(alias="isActive")
    balance: float
    tags: list[str]
    address: Address
    last_login: str | None = Field(default=None, alias="lastLogin")


user = User.model_validate(payload)
print(user.model_dump(by_alias=True))''',
        "map_headers": ["JSON value", "Python type"],
        "map": [
            ("42", "int"),
            ("12.5", "float (Decimal for money)"),
            ('"text"', "str"),
            ('"ada@example.com"', "EmailStr (needs pip install email-validator)"),
            ('"2026-01-05T09:30:00Z"', "datetime"),
            ("true", "bool"),
            ("null", "X | None = None"),
            ('["a","b"]', "list[str]"),
            ("{ ... }", "nested BaseModel"),
            ("camelCase key", "snake_case field with Field(alias=...)"),
        ],
        "pitfalls": [
            "With aliases, Pydantic expects the <em>alias</em> (<code>isActive</code>) on input. Set <code>populate_by_name=True</code> to also accept <code>is_active</code>.",
            "<code>model_dump()</code> outputs field names; pass <code>by_alias=True</code> to get the original camelCase keys back.",
            "Lax mode coerces <code>\"42\"</code> to <code>42</code>. Use <code>ConfigDict(strict=True)</code> if strings must be rejected.",
            "Pydantic v1 names changed in v2: <code>parse_obj</code> → <code>model_validate</code>, <code>.dict()</code> → <code>model_dump()</code>, <code>class Config</code> → <code>model_config</code>.",
        ],
    },
    "json-to-sql": {
        "label": "SQL",
        "output": '''-- PostgreSQL
CREATE TABLE users (
  id          BIGINT PRIMARY KEY,
  email       VARCHAR(255) NOT NULL UNIQUE,
  is_active   BOOLEAN NOT NULL DEFAULT TRUE,
  balance     NUMERIC(12, 2) NOT NULL DEFAULT 0,
  tags        JSONB NOT NULL DEFAULT '[]',
  address     JSONB,
  last_login  TIMESTAMPTZ
);''',
        "map_headers": ["JSON value", "PostgreSQL", "MySQL 8", "SQLite"],
        "map": [
            ("42", "INTEGER / BIGINT", "INT / BIGINT", "INTEGER"),
            ("12.5", "DOUBLE PRECISION", "DOUBLE", "REAL"),
            ("12.50 (money)", "NUMERIC(12,2)", "DECIMAL(12,2)", "NUMERIC"),
            ('"text"', "VARCHAR(n) / TEXT", "VARCHAR(n) / TEXT", "TEXT"),
            ('"2026-01-05T09:30:00Z"', "TIMESTAMPTZ", "DATETIME", "TEXT"),
            ("true", "BOOLEAN", "BOOLEAN (TINYINT(1))", "INTEGER 0/1"),
            ('["a","b"] / { ... }', "JSONB", "JSON", "TEXT + JSON functions"),
        ],
        "pitfalls": [
            "Store money as <code>NUMERIC</code>/<code>DECIMAL</code>, never as a floating-point column.",
            "One JSON sample can't tell you which columns are nullable, unique or the primary key. Review <code>NOT NULL</code>, <code>UNIQUE</code> and keys by hand, as in the example above.",
            "Arrays and nested objects work as <code>JSONB</code>, but if you filter or join on them often, move them to a child table (e.g. <code>user_tags</code>).",
            "Rename camelCase keys to snake_case columns; unquoted identifiers are folded to lower case in PostgreSQL.",
        ],
    },
}

YAML_PAGES = {
    "yaml-to-json": {
        "input": """service: api
replicas: 3
version: 1.10
enabled: yes
country: NO
port: "8080"
env:
  NODE_ENV: production
tags:
  - web
  - public""",
        "output": """{
  "service": "api",
  "replicas": 3,
  "version": 1.1,
  "enabled": "yes",
  "country": "NO",
  "port": "8080",
  "env": { "NODE_ENV": "production" },
  "tags": ["web", "public"]
}""",
        "note": "Output from a YAML 1.2 parser. A YAML 1.1 parser such as PyYAML turns <code>yes</code> into <code>true</code> and <code>NO</code> into <code>false</code>.",
        "cli": """# yq (mikefarah, v4)
yq -o=json '.' config.yaml

# Python (PyYAML)
python3 -c 'import sys, yaml, json; print(json.dumps(yaml.safe_load(sys.stdin), indent=2))' < config.yaml

# Kubernetes object straight from the cluster
kubectl get deployment api -o json""",
        "pitfalls": [
            "<code>version: 1.10</code> is a float, so it becomes <code>1.1</code>. Quote versions: <code>version: \"1.10\"</code>.",
            "YAML 1.1 parsers read <code>yes</code>, <code>no</code>, <code>on</code> and <code>off</code> as booleans (the \"Norway problem\": <code>country: NO</code> becomes <code>false</code>). GitHub Actions' <code>on:</code> key is the classic victim.",
            "Comments are lost, and anchors/aliases (<code>&amp;base</code>, <code>*base</code>, <code>&lt;&lt;:</code>) are expanded into copies.",
            "A file with several documents separated by <code>---</code> becomes several JSON values, not one.",
            "YAML forbids tab characters for indentation; a tab is the most common cause of a parse error.",
        ],
    },
    "json-to-yaml": {
        "input": """{
  "name": "api",
  "replicas": 3,
  "debug": false,
  "country": "NO",
  "zip": "07030",
  "command": ["node", "server.js"],
  "note": "line one\\nline two"
}""",
        "output": """name: api
replicas: 3
debug: false
country: "NO"
zip: "07030"
command:
  - node
  - server.js
note: |-
  line one
  line two""",
        "note": "Strings that would change type if left bare (<code>\"NO\"</code>, <code>\"07030\"</code>) must stay quoted; multi-line strings become block scalars.",
        "cli": """# yq (mikefarah, v4)
yq -P '.' config.json

# Python (PyYAML), keeping key order
python3 -c 'import sys, yaml, json; print(yaml.safe_dump(json.load(sys.stdin), sort_keys=False))' < config.json""",
        "pitfalls": [
            "Strings like <code>\"yes\"</code>, <code>\"no\"</code>, <code>\"on\"</code>, <code>\"07030\"</code> or <code>\"1e3\"</code> must be quoted in YAML or they are read back as booleans or numbers.",
            "PyYAML's <code>safe_dump</code> sorts keys alphabetically unless you pass <code>sort_keys=False</code>.",
            "Every JSON document is already valid YAML 1.2, so converting is about readability, not compatibility.",
            "Keep indentation at two spaces for Kubernetes, Docker Compose and GitHub Actions files; never use tabs.",
        ],
    },
}


def json_extra(slug):
    if slug in YAML_PAGES:
        d = YAML_PAGES[slug]
        src, dst = ("YAML", "JSON") if slug == "yaml-to-json" else ("JSON", "YAML")
        pitfalls = "".join(f"<li>{p}</li>" for p in d["pitfalls"])
        return f"""
          <h3>Worked Example: {src} In, {dst} Out</h3>
          {code(d["input"])}
          <p>becomes</p>
          {code(d["output"])}
          <p>{d["note"]}</p>
          <h3>Do the Same From the Command Line</h3>
          {code(d["cli"])}
          <h3>{src} to {dst} Gotchas</h3>
          <ul>{pitfalls}</ul>
        """
    d = JSON_TARGETS[slug]
    label = d["label"]
    rows = [[c(r[0])] + [c(x) for x in r[1:]] for r in d["map"]]
    pitfalls = "".join(f"<li>{p}</li>" for p in d["pitfalls"])
    return f"""
          <h3>Worked Example: One JSON Payload as {E(label)}</h3>
          {code(SAMPLE_JSON)}
          <p>A production-ready {E(label)} version of this payload, after a quick human review:</p>
          {code(d["output"])}
          <h3>JSON to {E(label)} Type Mapping</h3>
          {table(d["map_headers"], rows)}
          <h3>What to Check After Generating {E(label)}</h3>
          <ul>{pitfalls}</ul>
    """
