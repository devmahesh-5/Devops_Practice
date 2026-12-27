# AWS — Revision Notes

---

## 1. IAM (Identity and Access Management)

IAM controls **authentication** (who you are) and **authorization** (what you are allowed to do) across AWS resources. IAM is a **global** service (not tied to a single Region).

### Core Identities & Concepts

| Concept | Description | Key Notes |
| :--- | :--- | :--- |
| **Root User** | The identity created when the AWS account is opened | Has full unrestricted access. Enable **MFA**, do **not** create access keys, and do **not** use for daily work. |
| **IAM User** | Long-term identity representing a person or legacy app | Can have console password and/or access keys. Prefer **IAM Identity Center** for human users and **Roles** for apps. |
| **IAM Group** | A collection of IAM users | Permissions are attached to groups; a user can belong to **multiple groups**. Groups **cannot** be nested and **cannot** assume/be assigned IAM roles directly. |
| **IAM Role** | Temporary identity with permissions assumed on demand | Used by AWS services, cross-account users, and federated users. Uses short-term credentials via **STS**—no permanent passwords or access keys. |
| **Instance Profile** | Container that passes an IAM Role to an EC2 instance | Created automatically in the console; managed separately when using CLI/IaC. |
| **Permission Boundary** | Sets the **maximum** permissions an identity-based policy can grant | Can be attached to **IAM users or IAM roles** (not groups). Does **not** grant permissions on its own. |

> **Correction to keep in mind:** Permission boundaries apply to **IAM users and IAM roles**, **not** IAM groups.

---

## 2. ARNs (Amazon Resource Names)

An **ARN** uniquely identifies any AWS resource.

**General Format:**
```text
arn:partition:service:region:account-id:resource-type/resource-id
```

**Common Examples:**
- **IAM User:** `arn:aws:iam::123456789012:user/mahesh`
- **IAM Role:** `arn:aws:iam::123456789012:role/EC2-Admin-Role`
- **S3 Bucket (global, no region/account):** `arn:aws:s3:::my-app-bucket`
- **S3 Object:** `arn:aws:s3:::my-app-bucket/logs/app.log`
- **EC2 Instance:** `arn:aws:ec2:us-east-1:123456789012:instance/i-0abc123def456`

---

## 3. IAM Policies

Policies are JSON documents that define permissions (`Effect`, `Action`, `Resource`, and optional `Condition` / `Principal`).

### Policy Types

| Policy Type | Attached To | Contains `Principal`? | Use Case |
| :--- | :--- | :--- | :--- |
| **Identity-based** | IAM Users, Groups, or Roles | No | Grant permissions to an identity ("what can this user/role do?") |
| **Resource-based** | Resources (S3 bucket, SQS, KMS, Lambda, Role Trust Policy) | **Yes** | Define who can access the resource ("who can touch this bucket/role?"), including cross-account access |
| **Permissions Boundary** | IAM Users or Roles | No | Cap maximum effective permissions for delegated admins/developers |
| **Organizations SCP** | Org Root, OU, or AWS Account | No | Organization-wide maximum permission guardrails |
| **Session Policy** | Passed dynamically during `sts:AssumeRole` | No | Further restrict permissions for a specific temporary session |

### Identity-Based Policy Categories
- **AWS Managed Policies:** Maintained by AWS (e.g., `ReadOnlyAccess`, `AmazonS3ReadOnlyAccess`).
- **Customer Managed Policies:** Reusable policies you create and version (up to **5 versions** per managed policy). Preferred over inline policies.
- **Inline Policies:** Embedded directly inside a single user, group, or role (deleted if the identity is deleted).

### Policy Structure (Elements)
- `Version`: `"2012-10-17"` (always use this current policy language version).
- `Statement`: One or more permission rules containing:
  - `Effect`: `"Allow"` or `"Deny"`
  - `Action` / `NotAction`: Service API actions (e.g., `s3:GetObject`, `ec2:DescribeInstances`)
  - `Resource` / `NotResource`: Target ARNs (avoid `*` where possible—follow **least privilege**)
  - `Condition`: Optional filters (e.g., IP range, `aws:RequestedRegion`, `aws:MultiFactorAuthPresent`, tags)

*(Note: Before attaching any new or custom policy JSON in AWS, validate it with `aws accessanalyzer validate-policy`—illustrative notes here are not validated against a live AWS account.)*

### Common Policy Gotchas
- **`iam:PassRole`:** Needed when a user launches EC2/Lambda/ECS/Glue with an execution role. Never grant `iam:PassRole` on `Resource: "*"` (that allows escalating to any role in the account, such as Admin); restrict `Resource` to specific role ARNs and optionally `iam:PassedToService`.
- **`ForAllValues` + `Null` check:** `ForAllValues` evaluates to `true` if the context key is missing/empty. Always pair `ForAllValues:...` with `"Null": { "<key>": "false" }` on the same key when requiring the key to be present.

---

## 4. IAM Roles & Trust Relationships

Every IAM Role has **two** policies:
1. **Trust Policy (Resource-based):** Defines **who** is allowed to assume the role (`sts:AssumeRole`, `sts:AssumeRoleWithSAML`, or `sts:AssumeRoleWithWebIdentity`).
2. **Permissions Policy (Identity-based):** Defines **what** AWS actions the role can perform once assumed.

### Common Trust Principals
- **AWS Service:** e.g., `ec2.amazonaws.com`, `lambda.amazonaws.com`, `ecs-tasks.amazonaws.com`
- **Another AWS Account (Cross-Account):** `arn:aws:iam::999988887777:root` (or specific role ARN)
- **Federated Identity Provider:** SAML 2.0 or OIDC provider (e.g., GitHub Actions OIDC, Cognito)

### Confused Deputy Protection
When allowing an AWS service or third-party vendor to assume a role, restrict the trust policy with conditions so another tenant/account cannot trick the service into using your role:
- **For AWS service principals:** Include `aws:SourceAccount` and/or `aws:SourceArn`.
- **For third-party cross-account access:** Require `sts:ExternalId`.

---

## 5. AWS STS (Security Token Service)

STS issues **temporary, short-lived security credentials** (`AccessKeyId`, `SecretAccessKey`, `SessionToken`, and `Expiration`).

```bash
aws sts assume-role \
  --role-arn arn:aws:iam::123456789012:role/EC2-Admin-Role \
  --role-session-name DevOpsSession
```

### Key STS APIs & Rules
| API | Purpose |
| :--- | :--- |
| `sts:AssumeRole` | Assume an IAM role (same-account or cross-account) |
| `sts:AssumeRoleWithSAML` | Exchange a SAML 2.0 assertion for temporary AWS credentials |
| `sts:AssumeRoleWithWebIdentity` | Exchange an OIDC / JWT token (GitHub Actions, Google, Cognito) for AWS credentials |
| `sts:GetCallerIdentity` | Returns the current AWS Account ID, User/Role ARN, and UserID (never denied by permissions, great for debugging) |
| `sts:GetSessionToken` | Returns temporary MFA-authenticated credentials for an IAM user (cannot call IAM APIs unless MFA was included) |

- **Role Chaining:** Assuming Role B using credentials from Role A is limited to a **maximum session duration of 1 hour** (3600 seconds).
- **Cross-Account Opt-In Regions:** The **target** account (not the calling account) must have the opt-in region enabled.

---

## 6. Policy Evaluation Logic

When a principal makes an AWS API request, AWS evaluates all applicable policies in this order:

1. **Default Implicit Deny:** Everything is denied by default unless explicitly allowed.
2. **Explicit Deny Always Wins:** If **any** applicable policy (SCP, Resource-based, Permissions Boundary, Session Policy, or Identity-based) has an explicit `Deny`, the request is **immediately denied**.
3. **Organizations SCPs:** If the account is in an AWS Organization, the SCP hierarchy (Root → OU → Account) must allow the action.
4. **Resource-Based Policy (Same-Account Shortcut):** In the **same account**, an explicit `Allow` in a resource-based policy directly to an IAM user/role ARN grants access even without an identity-based `Allow` (and **bypasses permissions boundaries** for that same-account IAM user/role). Cross-account access generally requires an `Allow` in **both** the caller's identity policy and the target resource policy.
5. **Permissions Boundary:** If attached to the IAM user/role, the boundary must allow the action.
6. **Session Policy:** If the role was assumed with a session policy, the session policy must allow the action.
7. **Identity-Based Policy:** Must explicitly allow the action.

---

## 7. AWS Organizations & SCPs (Service Control Policies)

AWS Organizations lets you centrally manage and govern multiple AWS accounts.

- **SCPs set maximum available permissions** (guardrails)—they **never grant permissions** on their own. Identities inside an account still need IAM policies to actually perform actions.
- **Exceptions:** SCPs **do not** affect the **Management Account** or **Service-Linked Roles**.
- **Inheritance:** An action must be allowed at **every** level from Root → Parent OU(s) → Target Account. An explicit `Deny` at any level blocks the action for all child OUs/accounts below it.

### Where You Can Attach SCPs
1. **Root** – Applies to all member accounts in the organization (subject to inheritance).
2. **Organizational Unit (OU)** – Applies to all accounts in that OU and its child OUs.
3. **Individual AWS Account** – Applies directly to that specific account.

---

## 8. AWS IAM Identity Center (formerly AWS SSO)

**IAM Identity Center** is the AWS-recommended way to manage **human workforce access** across multiple AWS accounts and business applications.

### Why Use It Instead of IAM Users?
- No need to create and manage duplicate IAM users/passwords across dozens of AWS accounts.
- Single Sign-On (SSO) portal (`aws sso login` for CLI) with temporary credentials—no static access keys on developer laptops.

### Core Components
- **Identity Source:** Built-in Identity Center directory, AWS Managed Microsoft AD, or an external IdP (Okta, Microsoft Entra ID, Google Workspace, Ping).
- **SCIM (System for Cross-domain Identity Management):** Automatically syncs users and groups from an external IdP into IAM Identity Center.
- **Permission Sets:** Reusable collections of IAM policies (AWS managed, customer managed, inline, permissions boundaries). When assigned to an account, IAM Identity Center automatically creates and manages the corresponding IAM roles in that target account.
- **Assignments:** Link `(User or Group) + (Permission Set) + (AWS Account(s) or OU)`.

---

## 9. Identity Federation (SAML 2.0 & OIDC)

Federation lets external users or workloads sign in to AWS without creating IAM users.

### SAML 2.0 Federation (Enterprise SSO)
- Used by corporate Identity Providers (Okta, Entra ID, AD FS) to grant workforce access to the AWS Console/CLI.
- **How it works:**
  1. User signs in to the corporate IdP.
  2. IdP returns a signed **SAML assertion** (XML) containing the user's attributes and mapped IAM Role(s).
  3. AWS verifies the signature using the IdP metadata XML uploaded to IAM and calls `sts:AssumeRoleWithSAML` to issue temporary credentials.
- **Encrypted SAML Assertions (if enabled):** ACS endpoint is `https://<region-code>.signin.aws.amazon.com/saml/acs/<IdP-ID>` and the private key is uploaded in `.pem` format.
- *(For multi-account setups, prefer **IAM Identity Center** over configuring per-account IAM SAML providers manually.)*

### OIDC / Web Identity Federation (Apps & CI/CD)
- **Web/Mobile Apps:** Users log in via Google, Apple, Login with Amazon, or **Amazon Cognito Identity Pools**, which exchange the OIDC token for temporary AWS credentials via `sts:AssumeRoleWithWebIdentity`.
- **CI/CD Pipelines (e.g., GitHub Actions):** Add GitHub (`https://token.actions.githubusercontent.com`) as an **IAM OIDC Identity Provider** and trust it in an IAM Role conditioned on `token.actions.githubusercontent.com:sub` (repo/branch). GitHub Actions exchanges an OIDC JWT for short-lived STS credentials—**eliminating long-lived `AWS_ACCESS_KEY_ID` secrets**.

---

## 10. Security Best Practices, MFA & Auditing

- **MFA (Multi-Factor Authentication):**
  - Always enforce MFA on the **Root user** and any privileged IAM users.
  - Types: **FIDO2 / Passkeys** (YubiKey, biometrics), **Virtual MFA** (authenticator apps), **Hardware TOTP tokens**.
  - Enforce MFA in policies using `aws:MultiFactorAuthPresent: "true"` or `aws:MultiFactorAuthAge`.
- **Least Privilege & Access Analyzer:**
  - **IAM Access Analyzer** flags resources shared outside your account/org (S3 buckets, KMS keys, IAM roles), validates policies (`aws accessanalyzer validate-policy`), and can generate least-privilege policies from CloudTrail logs.
  - Use **IAM Credential Report** and **Last Accessed** data to remove unused users, roles, access keys, and permissions.
- **Avoid Long-Lived Access Keys:**
  - Use **IAM Identity Center** (`aws sso login`) for humans, **IAM Roles** for EC2/Lambda/ECS, and **OIDC** for GitHub Actions/CI.
  - Keep **CloudTrail** enabled across all regions (or as an Organization Trail) to audit every IAM and STS API call.
