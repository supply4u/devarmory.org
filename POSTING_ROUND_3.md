# DevArmory posting: round 3

One new article for dev.to. Best posted in the first or second week of January, a few days apart from the 410 vs 404 article in round 2.

- Read it first and change anything that doesn't sound like you.
- Tick the AI Disclosure box, since it was written with AI help.
- Reply to every comment on the first day.

---

## ☐ 1. dev.to: optional or nullable in Zod
**Go to:** https://dev.to/new

| Box on the page | What to put |
|---|---|
| **New post title here…** | `Optional or nullable? What one JSON sample gets wrong in Zod` |
| **Add up to 4 tags…** | `typescript`, `javascript`, `webdev`, `zod` |
| **Advanced Options** → **Canonical URL** | leave empty (this is a new article, not a copy of a page) |
| **AI Disclosure** | tick it |

**Post content:**
````markdown
Here's a user from an API response:

```json
{ "id": 1, "name": "Ada", "nickname": null }
```

And here's a schema that matches it exactly:

```ts
import { z } from "zod";

const User = z.object({
  id: z.number().int(),
  name: z.string(),
  nickname: z.null(),
});
```

It works until the next user has a nickname:

```ts
User.parse({ id: 2, name: "Grace", nickname: "Amazing Grace" });
// Invalid input: expected null, received string
```

The sample said `nickname` can be `null`. It couldn't say what else it can be.

## Missing and null are different
In JSON, a field can be absent, or it can be there with the value `null`. Zod treats those as two separate cases:

| Schema | Field missing | Field is `null` |
|---|---|---|
| `z.string()` | fails | fails |
| `z.string().optional()` | passes | fails |
| `z.string().nullable()` | fails | passes |
| `z.string().nullish()` | passes | passes |

Mixing up the middle two is an easy mistake. `.optional()` sounds like it should cover `null`, but it doesn't:

```ts
z.object({ phone: z.string().optional() }).parse({ phone: null });
// Invalid input: expected string, received null
```

## Defaults don't catch null either
`.default()` only fills in a missing value:

```ts
const Contact = z.object({ phone: z.string().default("none") });

Contact.parse({});              // { phone: "none" }
Contact.parse({ phone: null }); // throws
```

If you want both cases to end up the same, say so:

```ts
const Contact = z.object({
  phone: z.string().nullish().transform((v) => v ?? "none"),
});

Contact.parse({});              // { phone: "none" }
Contact.parse({ phone: null }); // { phone: "none" }
```

## Why not use nullish everywhere?
Because sometimes the difference means something. In many PATCH APIs, leaving a field out means "don't change it", and sending `null` means "clear it". Treat them as the same and you can wipe data that nobody asked you to touch.

JavaScript makes this easy to get wrong, because `undefined` disappears when you send it:

```ts
JSON.stringify({ phone: undefined }); // '{}'
JSON.stringify({ phone: null });      // '{"phone":null}'
```

## Use more than one sample
Two records tell you much more than one:

```json
[
  { "id": 1, "name": "Ada", "nickname": null },
  { "id": 2, "name": "Grace", "nickname": "Amazing Grace", "phone": "555-0100" }
]
```

Now you can see that `nickname` is always there but sometimes `null`, and `phone` is sometimes missing:

```ts
const Users = z.array(z.object({
  id: z.number().int(),
  name: z.string(),
  nickname: z.string().nullable(),
  phone: z.string().optional(),
}));
```

It's still a guess. A field that shows up in every sample can be missing from the next one, so check the API docs when there are any.

I built a free converter that compares the items in an array this way: [JSON to Zod](https://devarmory.org/json-to-zod/). It runs in your browser, so the JSON isn't uploaded. The site has ads.

I ran the examples on Zod 4. Zod 3 words its error messages differently.

Do you keep `null` and missing separate in your own APIs, or treat them as the same thing?
````

---

## ☐ 2. Reddit: r/typescript
**Go to:** https://www.reddit.com/r/typescript/submit (Text post, Markdown editor). Read the sidebar rules first.

**Title:** `z.string().optional() rejects null, and one JSON sample can't tell you which you need`

**Body:**
````markdown
An easy mistake when writing a Zod schema from an API response:

```ts
z.object({ phone: z.string().optional() }).parse({ phone: null });
// throws: expected string, received null
```

`.optional()` allows a missing field, `.nullable()` allows `null`, and `.nullish()` allows both. `.default()` doesn't catch `null` either.

The other half of the problem is generating a schema from a single response. If `nickname` is `null` in your sample you get `z.null()`, which breaks on the first user who has one. Comparing several records helps: you can see which fields are sometimes null and which are sometimes missing. It's still a guess, so check the API docs when there are any.

I built a free converter that compares array items this way (runs in the browser, the site has ads): https://devarmory.org/json-to-zod/

Do you keep null and missing separate in your APIs, or normalize them at the boundary?
````
