# Security Audit – Recipe API

Date: 2026-11-27
Auditor: Nick Adams

## 1. Password Storage

- Checked users table in DB.
- Password column contains hashes like `scrypt:32768:8:.....` (long random strings).
- No plaintext passwords visible.

✅ Safe password storage confirmed.

---

## 2. Authentication Behavior

Test route: `GET /recipes/5` (protected)

- No token → `401 Unauthorized`
- Invalid token (`Bearer this.is.not.a.real.token`) → `403 Forbidden`
- Valid token → `200 OK`

Notes:
- App correctly blocks anonymous users.
- Invalid token is treated as `403` instead of `401` (semantics issue only, not an exploit).

---

## 3. Ownership & Access Control

### Read – `GET /recipes/5`

- Owner (User A, recipe owner) → `200 OK`, sees recipe.
- Non-owner (User B, authenticated) → `403 Forbidden`, recipe not exposed.

✅ Owner-only access enforced for non-public recipes.

### Delete – `DELETE /recipes/5`

- Owner (User A):
  - `DELETE /recipes/5` → `204 No Content`
  - Follow-up `GET /recipes/5` → `404 Not Found`
  - ✅ Recipe actually deleted.

- Non-owner (User B with valid token):
  - `DELETE /recipes/5` → `401 Unauthorized`
  - ✅ Blocked; recipe not deleted by non-owner.

Note:
- Non-owner is reported as `401` instead of `403`, but action is still blocked and no side effect occurs.

---

## 4. Regression Check – Old Exploit

Old exploit retest:

- Previous issue: `GET /recipes/4` was abusable.
- Now:
  - `GET /recipes/4` → `401 Unauthorized`
  - No side effects observed.

✅ Exploit no longer works.

---

## 5. Overall Assessment

- Passwords are stored as secure one-way hashes.
- Protected routes reject anonymous callers with `401`.
- Ownership checks work for reads and deletes:
  - Owners can manage their own recipes.
  - Non-owners are blocked from accessing or deleting others’ recipes.
- Known past exploit (`GET /recipes/4`) now fails safely with no side effects.

The API, as implemented today, holds up under the tested attacks.