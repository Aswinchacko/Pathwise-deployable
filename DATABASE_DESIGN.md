# PathWise Database Design Documentation

## Database Information
- **Database Name:** pathwise
- **Database Type:** MongoDB
- **Connection URL:** mongodb://localhost:27017
- **Total Collections:** 10 (9 MongoDB + 1 JSON File)
- **Document Version:** 1.3
- **Last Updated:** October 21, 2025

---

## 📑 Table of Contents

### Collection Tables
1. [users](#table-1-users) - User authentication and profiles
2. [roadmap](#table-2-roadmap) - Learning roadmaps and paths
3. [discussions](#table-3-discussions) - Community forum discussions
4. [subscriptions](#table-4-subscriptions) - Payment and subscription plans
5. [resources](#table-5-resources) - Learning resources library
6. [scraping_jobs](#table-6-scraping_jobs) - Web scraping job tracking
7. [mentors](#table-7-mentors) - Mentor profiles from web
8. [chats](#table-8-chats) - Chatbot conversation history
9. [jobs_cache](#table-9-jobs_cache) - Cached job listings
10. [projects](#table-10-projects) - AI project recommendations

### Additional Sections
- [Database Relationships](#database-relationships--summary)
- [Index Summary](#index-summary)
- [Data Size Estimates](#data-size-estimates)
- [Security Considerations](#security-considerations)
- [MongoDB Configuration](#mongodb-configuration)

---

## 📊 Collections Overview

| # | Collection | Storage | Records | Fields | Primary Key | Description |
|---|------------|---------|---------|--------|-------------|-------------|
| 1 | users | MongoDB | 1K-10K | 31 | _id (ObjectId) | User authentication and profiles |
| 2 | roadmap | MongoDB | 810+ | 18 | _id (ObjectId) | Learning roadmaps and paths |
| 3 | discussions | MongoDB | 100-1K | 11 | _id (ObjectId) | Community forum discussions |
| 4 | subscriptions | MongoDB | 1K-10K | 13 | _id (ObjectId) | Subscription plans and payments |
| 5 | resources | MongoDB | 1K-10K | 20 | _id (ObjectId) | Learning resources library |
| 6 | scraping_jobs | MongoDB | 100-1K | 15 | _id (ObjectId) | Web scraping job tracking |
| 7 | mentors | MongoDB | 1K-10K | 23 | _id (ObjectId) | Mentor profiles from web |
| 8 | chats | MongoDB | 5K-50K | 8 | _id (ObjectId) | Chatbot conversation history |
| 9 | jobs_cache | MongoDB | 1K-5K | 6 | _id (ObjectId) | Cached job listings (TTL: 6h) |
| 10 | projects | JSON File | Variable | 13 | id (Number) | AI project recommendations |

**Total Estimated Size:** 37-365 MB (scales with user base)

---

# Collection Tables

## Table 1: users

**Collection Name:** `users`  
**Description:** Stores user authentication, profile information, OAuth data, and preferences  
**Primary Key:** `_id` (ObjectId)

| No | Field Name | Data Type (Size) | Key | Constraints | Description |
|----|------------|------------------|-----|-------------|-------------|
| 1 | _id | ObjectId | PRIMARY KEY | Required, Unique, Auto-generated | MongoDB document identifier |
| 2 | firstName | String(255) | | Required, Trim | User's first name |
| 3 | lastName | String(255) | | Conditional Required, Trim | User's last name (not required for OAuth users) |
| 4 | email | String(255) | UNIQUE INDEX | Required, Unique, Lowercase, Trim, Email format | User's email address |
| 5 | password | String(255) | | Conditional Required, Min: 6, Bcrypt hashed | Hashed password (not required for OAuth) |
| 6 | googleId | String(255) | SPARSE UNIQUE INDEX | Unique, Sparse | Google OAuth identifier |
| 7 | googleEmail | String(255) | SPARSE UNIQUE INDEX | Unique, Sparse | Email from Google OAuth |
| 8 | githubId | String(255) | SPARSE UNIQUE INDEX | Unique, Sparse | GitHub OAuth identifier |
| 9 | githubUsername | String(255) | SPARSE UNIQUE INDEX | Unique, Sparse | Username from GitHub OAuth |
| 10 | linkedinId | String(255) | SPARSE UNIQUE INDEX | Unique, Sparse | LinkedIn OAuth identifier |
| 11 | linkedinEmail | String(255) | SPARSE UNIQUE INDEX | Unique, Sparse | Email from LinkedIn OAuth |
| 12 | role | String(50) | | Enum: ['user', 'admin', 'moderator'], Default: 'user' | User role for authorization |
| 13 | isAdmin | Mixed | | Default: false | Admin flag (boolean or string "true") |
| 14 | isActive | Boolean | | Default: true | Account activation status |
| 15 | lastLogin | Date | | Default: Date.now | Last login timestamp |
| 16 | full_name | String(255) | | Optional | Full name from resume |
| 17 | phone | String(20) | | Optional | Contact phone number |
| 18 | location | String(255) | | Optional | User's geographic location |
| 19 | summary | String(1000) | | Optional | Professional bio/summary |
| 20 | skills | Array[String] | | Optional | List of user skills |
| 21 | education | Array[Object] | | Optional | Education history |
| 21.1 | └─ degree | String(255) | | Optional | Degree name |
| 21.2 | └─ institution | String(255) | | Optional | Educational institution |
| 21.3 | └─ year_start | String(10) | | Optional | Start year |
| 21.4 | └─ year_end | String(10) | | Optional | End year |
| 21.5 | └─ dates | String(100) | | Optional | Date range string |
| 21.6 | └─ gpa | String(10) | | Optional | GPA score |
| 22 | experience | Array[Object] | | Optional | Work experience history |
| 22.1 | └─ role | String(255) | | Optional | Job role |
| 22.2 | └─ title | String(255) | | Optional | Job title |
| 22.3 | └─ company | String(255) | | Optional | Company name |
| 22.4 | └─ year_start | String(10) | | Optional | Start year |
| 22.5 | └─ year_end | String(10) | | Optional | End year |
| 22.6 | └─ dates | String(100) | | Optional | Date range |
| 22.7 | └─ description | String(1000) | | Optional | Job description |
| 23 | projects | Array[Object] | | Optional | User projects |
| 23.1 | └─ title | String(255) | | Optional | Project title |
| 23.2 | └─ description | String(1000) | | Optional | Project description |
| 23.3 | └─ technologies | Array[String] | | Optional | Technologies used |
| 23.4 | └─ url | String(500) | | Optional | Project URL |
| 24 | certifications | Array[String] | | Optional | List of certifications |
| 25 | languages | Array[String] | | Optional | Spoken languages |
| 26 | profileData | Object | | Optional | Legacy profile data |
| 26.1 | └─ skills | Array[String] | | Optional | Legacy skills |
| 26.2 | └─ experience | String(1000) | | Optional | Legacy experience text |
| 26.3 | └─ education | String(1000) | | Optional | Legacy education text |
| 26.4 | └─ bio | String(1000) | | Optional | Legacy bio |
| 26.5 | └─ avatar | String(500) | | Optional | Avatar image URL |
| 27 | preferences | Object | | Optional | User preferences |
| 27.1 | └─ emailNotifications | Boolean | | Default: true | Email notification setting |
| 27.2 | └─ weeklyReports | Boolean | | Default: false | Weekly report setting |
| 27.3 | └─ theme | String(20) | | Enum: ['light','dark','auto'], Default: 'auto' | UI theme preference |
| 28 | premium | Boolean | | Default: false | Premium subscription flag |
| 29 | subscription_plan | String(50) | | Optional | Current plan (free/pro/enterprise) |
| 30 | createdAt | Date | | Auto-generated | Record creation timestamp |
| 31 | updatedAt | Date | | Auto-generated | Record update timestamp |

**Indexes:**
- PRIMARY: `_id`
- UNIQUE: `email`
- SPARSE UNIQUE: `googleId`, `googleEmail`, `githubId`, `githubUsername`, `linkedinId`, `linkedinEmail`

**Relationships:**
- One-to-Many: `users._id` → `roadmap.user_id`
- One-to-Many: `users._id` → `discussions.authorId`
- One-to-One: `users._id` → `subscriptions.user_id`
- One-to-Many: `users._id` → `chats.user_id`

## Table 2: roadmap

**Collection Name:** `roadmap`  
**Description:** Stores learning roadmaps including CSV-imported templates and user-generated custom roadmaps  
**Primary Key:** `_id` (ObjectId)

| No | Field Name | Data Type (Size) | Key | Constraints | Description |
|----|------------|------------------|-----|-------------|-------------|
| 1 | _id | ObjectId | PRIMARY KEY | Required, Unique, Auto-generated | MongoDB document identifier |
| 2 | csv_id | Number | | Optional | Original CSV record ID (imported roadmaps) |
| 3 | roadmap_id | String(100) | UNIQUE INDEX | Optional, Unique | Custom roadmap ID (roadmap_YYYYMMDD_HHMMSS_XXXX) |
| 4 | title | String(500) | | Required | Roadmap title/name |
| 5 | goal | String(500) | | Required | Learning goal/objective description |
| 6 | domain | String(255) | INDEX | Required | Domain category (Frontend, Data Science, etc.) |
| 7 | roadmap_text | Text | | Optional | Original unstructured roadmap text |
| 8 | steps | Array[Object] | | Required | Structured learning steps/phases |
| 8.1 | └─ category | String(255) | | Required | Step category/phase name |
| 8.2 | └─ skills | Array[String] | | Required | Skills to learn in this step |
| 8.3 | └─ description | String(1000) | | Optional | Step description |
| 9 | difficulty | String(50) | | Optional, Enum: ['Beginner','Intermediate','Advanced'] | Difficulty level |
| 10 | estimated_hours | Number | | Optional | Estimated completion hours |
| 11 | prerequisites | String(1000) | | Optional | Required prerequisites |
| 12 | learning_outcomes | String(1000) | | Optional | Expected learning outcomes |
| 13 | source | String(50) | INDEX | Required, Enum: ['csv_import','user_generated','chat_generated'] | Roadmap source type |
| 14 | dataset_source | String(255) | | Optional | CSV file source name |
| 15 | user_id | String(50) | INDEX | Conditional Required (user_generated) | User who created the roadmap |
| 16 | chat_id | String(100) | | Optional | Source chat session ID |
| 17 | created_at | Date | | Required, Default: Date.now | Creation timestamp |
| 18 | updated_at | Date | | Optional | Last update timestamp |

**Indexes:**
- PRIMARY: `_id`
- UNIQUE: `roadmap_id`
- INDEX: `domain`, `source`, `user_id`
- COMPOUND: `{user_id: 1, source: 1}`

**Relationships:**
- Many-to-One: `roadmap.user_id` → `users._id`

---

## Table 3: discussions

**Collection Name:** `discussions`  
**Description:** Stores community forum discussions and comments  
**Primary Key:** `_id` (ObjectId)

| No | Field Name | Data Type (Size) | Key | Constraints | Description |
|----|------------|------------------|-----|-------------|-------------|
| 1 | _id | ObjectId | PRIMARY KEY | Required, Unique, Auto-generated | MongoDB document identifier |
| 2 | title | String(500) | | Required, Trim | Discussion thread title |
| 3 | description | Text | | Required, Trim | Discussion description/body content |
| 4 | author | String(255) | | Required, Trim | Author display name |
| 5 | authorId | ObjectId | FOREIGN KEY | Required, Ref: 'users._id' | Reference to user who created discussion |
| 6 | category | String(100) | | Required, Enum, Default: 'Web Development' | Discussion category |
| 7 | views | Number | | Default: 0, Min: 0 | Total view count |
| 8 | likes | Number | | Default: 0, Min: 0 | Total like count |
| 9 | comments | Array[Object] | | Default: [] | Array of nested comments |
| 9.1 | └─ text | String(2000) | | Required, Trim | Comment text content |
| 9.2 | └─ author | String(255) | | Required, Trim | Comment author name |
| 9.3 | └─ authorId | ObjectId | FOREIGN KEY | Required, Ref: 'users._id' | Reference to comment author |
| 9.4 | └─ likes | Number | | Default: 0, Min: 0 | Comment like count |
| 9.5 | └─ createdAt | Date | | Auto-generated | Comment creation timestamp |
| 9.6 | └─ updatedAt | Date | | Auto-generated | Comment update timestamp |
| 10 | createdAt | Date | | Auto-generated | Discussion creation timestamp |
| 11 | updatedAt | Date | | Auto-generated | Discussion update timestamp |

**Indexes:**
- PRIMARY: `_id`
- FOREIGN KEY: `authorId` → `users._id`

**Virtual Fields:**
- `replies` (computed): Returns `comments.length`

**Category Enum Values:**
- 'Web Development', 'Data Science', 'Career Advice', 'Development', 'Mobile Development', 'DevOps'

**Relationships:**
- Many-to-One: `discussions.authorId` → `users._id`
- Many-to-One: `comments.authorId` → `users._id`

---

## Table 4: subscriptions

**Collection Name:** `subscriptions`  
**Description:** Stores user subscription plans, payment information, and Razorpay transactions  
**Primary Key:** `_id` (ObjectId)

| No | Field Name | Data Type (Size) | Key | Constraints | Description |
|----|------------|------------------|-----|-------------|-------------|
| 1 | _id | ObjectId | PRIMARY KEY | Required, Unique, Auto-generated | MongoDB document identifier |
| 2 | user_id | String(50) | INDEX | Required | User ID reference |
| 3 | plan | String(50) | | Required, Enum: ['free','pro','enterprise'] | Subscription plan tier |
| 4 | status | String(50) | | Required, Enum: ['active','canceled','expired','trial'] | Current subscription status |
| 5 | start_date | Date | | Required | Subscription activation date |
| 6 | end_date | Date | | Optional | Subscription expiration date (null for free) |
| 7 | razorpay_order_id | String(100) | | Optional | Razorpay order identifier |
| 8 | razorpay_payment_id | String(100) | | Optional | Razorpay payment transaction ID |
| 9 | razorpay_signature | String(255) | | Optional | Payment verification signature (HMAC SHA256) |
| 10 | trial_end | Date | | Optional | Trial period end date |
| 11 | is_test_payment | Boolean | | Default: false | Test/dummy payment flag for development |
| 12 | createdAt | Date | | Auto-generated | Record creation timestamp |
| 13 | updatedAt | Date | | Auto-generated | Record update timestamp |

**Indexes:**
- PRIMARY: `_id`
- INDEX: `user_id`

**Plan Features:**

| Feature | Free | Pro (₹799/mo) | Enterprise (₹2999/mo) |
|---------|------|---------------|----------------------|
| Roadmaps | 2 | Unlimited | Unlimited |
| Projects | 3 | Unlimited | Unlimited |
| Resources | 10 | Unlimited | Unlimited |
| Job Opportunities | 0 | Unlimited | Unlimited |
| Mentorship | ✗ | ✓ | ✓ |
| Advanced Analytics | ✗ | ✓ | ✓ |
| Priority Support | ✗ | ✓ | ✓ |
| Team Collaboration | ✗ | ✗ | ✓ |
| API Access | ✗ | ✗ | ✓ |
| White Label | ✗ | ✗ | ✓ |

**Relationships:**
- One-to-One: `subscriptions.user_id` → `users._id`

---

## Table 5: resources

**Collection Name:** `resources`  
**Description:** Stores learning resources including courses, tutorials, documentation, and interactive content  
**Primary Key:** `_id` (ObjectId)

| No | Field Name | Data Type (Size) | Key | Constraints | Description |
|----|------------|------------------|-----|-------------|-------------|
| 1 | _id | ObjectId | PRIMARY KEY | Required, Unique, Auto-generated | MongoDB document identifier |
| 2 | id | String(100) | UNIQUE INDEX | Required, Unique | Custom resource identifier |
| 3 | title | String(200) | | Required, Trim, Max: 200 | Resource title/name |
| 4 | description | String(1000) | | Required, Trim, Max: 1000 | Resource description |
| 5 | url | String(500) | | Required, URL validation | Resource link/URL |
| 6 | type | String(50) | INDEX | Required, Enum | Resource type category |
| 7 | difficulty | String(50) | INDEX | Required, Enum: ['Beginner','Intermediate','Advanced'] | Difficulty level |
| 8 | duration | String(50) | | Required, Trim | Estimated duration (e.g., "2 hours", "3 weeks") |
| 9 | domain | String(100) | INDEX | Required, Trim | Domain/category |
| 10 | skill | String(100) | INDEX | Required, Trim | Primary skill covered |
| 11 | color | String(7) | | Default: '#3B82F6' | Hex color code for UI display |
| 12 | source | String(100) | | Required, Trim | Resource source/provider website |
| 13 | tags | Array[String] | | Optional | Array of searchable tags |
| 14 | rating | Number | | Min: 0, Max: 5, Default: 0 | Average user rating (0-5 stars) |
| 15 | views | Number | | Default: 0, Min: 0 | Total view count |
| 16 | isActive | Boolean | INDEX | Default: true | Active/published status |
| 17 | lastScraped | Date | | Default: Date.now | Last web scraping timestamp |
| 18 | metadata | Object | | Optional | Additional resource metadata |
| 18.1 | └─ author | String(255) | | Optional | Content author/creator |
| 18.2 | └─ language | String(50) | | Optional | Content language (en, es, fr, etc.) |
| 18.3 | └─ lastUpdated | Date | | Optional | Content last update date |
| 18.4 | └─ price | String(50) | | Optional | Resource price (Free, $19.99, etc.) |
| 18.5 | └─ prerequisites | Array[String] | | Optional | Required prerequisites |
| 18.6 | └─ learningOutcomes | Array[String] | | Optional | Expected learning outcomes |
| 19 | createdAt | Date | | Auto-generated | Record creation timestamp |
| 20 | updatedAt | Date | | Auto-generated | Record update timestamp |

**Indexes:**
- PRIMARY: `_id`
- UNIQUE: `id`
- INDEX: `type`, `difficulty`, `domain`, `skill`, `isActive`
- COMPOUND: `{domain: 1, skill: 1}`, `{type: 1, difficulty: 1}`

**Type Enum Values:**
- 'Tutorial', 'Course', 'Documentation', 'Interactive', 'Book', 'Guide', 'Project', 'Video', 'Article', 'Tool'

**Relationships:**
- None (standalone collection)

---

## Table 6: scraping_jobs

**Collection Name:** `scraping_jobs`  
**Description:** Tracks web scraping jobs for resource collection, status monitoring, and error logging  
**Primary Key:** `_id` (ObjectId)

| No | Field Name | Data Type (Size) | Key | Constraints | Description |
|----|------------|------------------|-----|-------------|-------------|
| 1 | _id | ObjectId | PRIMARY KEY | Required, Unique, Auto-generated | MongoDB document identifier |
| 2 | id | String(100) | UNIQUE INDEX | Required, Unique, Auto-generated | Job ID (job-TIMESTAMP-RANDOM) |
| 3 | source | String(255) | INDEX | Required, Trim | Scraping source website name |
| 4 | status | String(50) | INDEX | Required, Enum, Default: 'pending' | Current job status |
| 5 | startedAt | Date | | Default: Date.now | Job start timestamp |
| 6 | completedAt | Date | | Optional | Job completion timestamp |
| 7 | duration | Number | | Optional, Milliseconds | Total job duration in milliseconds |
| 8 | resourcesFound | Number | | Default: 0, Min: 0 | Total resources discovered |
| 9 | resourcesAdded | Number | | Default: 0, Min: 0 | New resources added to database |
| 10 | resourcesUpdated | Number | | Default: 0, Min: 0 | Existing resources updated |
| 11 | errors | Array[Object] | | Default: [] | Array of error logs |
| 11.1 | └─ message | String(1000) | | Required | Error message description |
| 11.2 | └─ timestamp | Date | | Default: Date.now | Error occurrence timestamp |
| 11.3 | └─ url | String(500) | | Optional | URL where error occurred |
| 12 | configuration | Object | | Optional | Scraping configuration settings |
| 12.1 | └─ maxPages | Number | | Optional, Min: 1 | Maximum pages to scrape |
| 12.2 | └─ delay | Number | | Optional, Milliseconds | Delay between requests (ms) |
| 12.3 | └─ userAgent | String(255) | | Optional | User agent string for requests |
| 12.4 | └─ timeout | Number | | Optional, Milliseconds | Request timeout (ms) |
| 13 | metadata | Object | | Optional | Job execution metadata |
| 13.1 | └─ totalPages | Number | | Optional, Min: 0 | Total pages attempted |
| 13.2 | └─ processedPages | Number | | Optional, Min: 0 | Successfully processed pages |
| 13.3 | └─ skippedPages | Number | | Optional, Min: 0 | Skipped pages |
| 13.4 | └─ duplicateResources | Number | | Optional, Min: 0 | Duplicate resources found |
| 14 | createdAt | Date | | Auto-generated | Record creation timestamp |
| 15 | updatedAt | Date | | Auto-generated | Record update timestamp |

**Indexes:**
- PRIMARY: `_id`
- UNIQUE: `id`
- INDEX: `source`, `status`
- COMPOUND: `{status: 1, startedAt: -1}`, `{source: 1, status: 1}`

**Status Enum Values:**
- 'pending', 'running', 'completed', 'failed', 'cancelled'

**Relationships:**
- None (standalone collection)

---

## Table 7: mentors

**Collection Name:** `mentors`  
**Description:** Stores mentor profiles from LinkedIn, GitHub, and other professional networks  
**Primary Key:** `_id` (ObjectId)

| No | Field Name | Data Type (Size) | Key | Constraints | Description |
|----|------------|------------------|-----|-------------|-------------|
| 1 | _id | ObjectId | PRIMARY KEY | Required, Unique, Auto-generated | MongoDB document identifier |
| 2 | name | String(255) | | Required | Mentor's full name |
| 3 | title | String(255) | | Required | Current job title/position |
| 4 | company | String(255) | | Optional | Current company/organization |
| 5 | location | String(255) | | Optional | Geographic location (city, country) |
| 6 | profile_url | String(500) | UNIQUE INDEX | Required, Unique | Profile URL (LinkedIn, GitHub, personal site) |
| 7 | headline | String(500) | | Required | Professional headline/tagline |
| 8 | about | String(500) | | Optional, Max: 500 | Professional bio/summary |
| 9 | experience_years | Number | | Optional, Min: 0 | Total years of professional experience |
| 10 | connections | String(20) | | Optional | Connection count display (e.g., "500+", "1000+") |
| 11 | avatar_url | String(500) | | Optional | Profile picture/avatar URL |
| 12 | skills | Array[String] | | Default: [] | Array of professional skills |
| 13 | user_id | String(50) | INDEX | Required | User who requested this mentor match |
| 14 | search_query | String(500) | | Required | Search query/keywords used to find mentor |
| 15 | roadmap_goal | String(500) | | Required | User's roadmap/learning goal |
| 16 | domain | String(255) | | Required | Professional domain/field |
| 17 | scraped_at | String(50) | | Required, ISO 8601 | Timestamp of profile scraping |
| 18 | is_ai_generated | Boolean | | Default: false | AI-generated profile vs real scraped profile |
| 19 | is_real_profile | Boolean | | Default: true | Real profile validation flag |
| 20 | search_method | String(100) | | Optional | Scraping method (serper_google_search, groq_generation) |
| 21 | search_source | String(50) | | Optional, Enum: ['real','ai'] | Profile source type |
| 22 | source_type | String(50) | | Optional | Platform type (linkedin, github, blog, website) |
| 23 | is_curated | Boolean | | Default: false | Manually curated/verified profile |

**Indexes:**
- PRIMARY: `_id`
- UNIQUE: `profile_url`
- INDEX: `user_id`
- COMPOUND: `{user_id: 1, profile_url: 1}`

**Relationships:**
- Many-to-One: `mentors.user_id` → `users._id`

---

## Table 8: chats

**Collection Name:** `chats`  
**Description:** Stores Groq-powered chatbot conversation history and messages  
**Primary Key:** `_id` (ObjectId)

| No | Field Name | Data Type (Size) | Key | Constraints | Description |
|----|------------|------------------|-----|-------------|-------------|
| 1 | _id | ObjectId | PRIMARY KEY | Required, Unique, Auto-generated | MongoDB document identifier |
| 2 | chat_id | String(36) | INDEX | Required, Unique, UUID v4 | Chat session identifier |
| 3 | user_id | String(50) | INDEX | Required | User ID reference |
| 4 | title | String(100) | | Required, Max: 100 | Chat title/conversation summary |
| 5 | created_at | String(50) | | Required, ISO 8601 | Chat creation timestamp |
| 6 | last_message_at | String(50) | INDEX | Required, ISO 8601 | Last message timestamp (for sorting) |
| 7 | messages | Array[Object] | | Default: [] | Array of conversation messages |
| 7.1 | └─ id | String(36) | | Required, UUID v4 | Individual message identifier |
| 7.2 | └─ role | String(20) | | Required, Enum: ['user','assistant','system'] | Message sender role |
| 7.3 | └─ content | Text | | Required | Message text content (supports markdown) |
| 7.4 | └─ timestamp | String(50) | | Required, ISO 8601 | Message timestamp |
| 8 | message_count | Number | | Default: 0, Min: 0 | Total number of messages in conversation |

**Indexes:**
- PRIMARY: `_id`
- UNIQUE COMPOUND: `{user_id: 1, chat_id: 1}`
- INDEX: `{last_message_at: -1}` (descending, for sorting recent chats)

**Relationships:**
- Many-to-One: `chats.user_id` → `users._id`

---

## Table 9: jobs_cache

**Collection Name:** `jobs_cache`  
**Description:** Temporary cache for job listings from LinkedIn, Indeed, Glassdoor, and Google Jobs  
**Primary Key:** `_id` (ObjectId)

| No | Field Name | Data Type (Size) | Key | Constraints | Description |
|----|------------|------------------|-----|-------------|-------------|
| 1 | _id | ObjectId | PRIMARY KEY | Required, Unique, Auto-generated | MongoDB document identifier |
| 2 | user_id | String(50) | INDEX | Required | User ID reference |
| 3 | query | String(500) | | Required | Job search query/keywords |
| 4 | jobs | Array[Object] | | Required | Array of cached job listings |
| 4.1 | └─ id | String(100) | | Required | Unique job listing identifier |
| 4.2 | └─ title | String(255) | | Required | Job title/position |
| 4.3 | └─ company | String(255) | | Required | Company/employer name |
| 4.4 | └─ location | String(255) | | Required | Job location (city, country or "Remote") |
| 4.5 | └─ salary | String(100) | | Optional | Salary range or compensation |
| 4.6 | └─ description | Text | | Required | Job description and details |
| 4.7 | └─ requirements | Array[String] | | Required | Job requirements and qualifications |
| 4.8 | └─ url | String(500) | | Required | Job application/details URL |
| 4.9 | └─ posted_date | String(50) | | Required | Job posting date (ISO 8601) |
| 4.10 | └─ remote | Boolean | | Required | Remote work availability flag |
| 4.11 | └─ source | String(100) | | Required | Job source (LinkedIn, Indeed, Glassdoor, etc.) |
| 4.12 | └─ match_score | Number | | Optional, Min: 0, Max: 100 | AI-calculated match score (0-100) |
| 5 | fetched_at | Date | | Required, Default: Date.now | Cache creation timestamp |
| 6 | expires_at | Date | TTL INDEX | Required | Cache expiration timestamp (auto-delete) |

**Indexes:**
- PRIMARY: `_id`
- INDEX: `user_id`
- TTL INDEX: `expires_at` (automatic document deletion)
- COMPOUND: `{user_id: 1, query: 1}`

**Cache Settings:**
- **TTL (Time To Live):** 6 hours
- **Auto-Cleanup:** Enabled via TTL index

**Relationships:**
- Many-to-One: `jobs_cache.user_id` → `users._id`

---

## Table 10: projects

**Collection Name:** `projects` (JSON File Storage)  
**Description:** AI-generated project recommendations stored in JSON file for fast access  
**Primary Key:** `id` (Number)  
**Storage:** `project_recommendation_service/ai_projects.json`

| No | Field Name | Data Type (Size) | Key | Constraints | Description |
|----|------------|------------------|-----|-------------|-------------|
| 1 | id | Number | PRIMARY KEY | Required, Unique, Auto-increment | Project identifier |
| 2 | title | String(255) | | Required | Project title/name |
| 3 | description | String(2000) | | Required | Detailed project description |
| 4 | difficulty | String(50) | | Required, Enum: ['Beginner','Intermediate','Advanced'] | Project difficulty level |
| 5 | skills | Array[String] | | Required, Min length: 1 | Required skills and technologies |
| 6 | duration | String(100) | | Required | Estimated completion time (e.g., "1-2 weeks") |
| 7 | category | String(100) | | Required | Project category (web-dev, ai-ml, data-science, mobile-dev) |
| 8 | rating | Number | | Default: 4.5, Min: 0, Max: 5 | Average project rating (0-5 stars) |
| 9 | students | Number | | Default: 0, Min: 0 | Number of students who started this project |
| 10 | topics | Array[String] | | Default: [] | Related learning topics/tags |
| 11 | unlocked | Boolean | | Default: false | Premium access status |
| 12 | saved | Boolean | | Default: false | User bookmark status |
| 13 | phase | String(255) | | Optional | Associated roadmap phase name |

**Storage Details:**
- **Format:** JSON Array
- **File Location:** `project_recommendation_service/ai_projects.json`
- **Access Method:** File system read/write
- **Backup:** Included in repository

**Note:** This collection uses JSON file storage instead of MongoDB for faster access and simpler deployment.

**Relationships:**
- Conceptual link: `projects.phase` relates to `roadmap.steps.category` (not enforced)

# Database Relationships & Summary

## Entity Relationship Diagram

```
┌─────────────┐
│    users    │◄──────────────┐
│  (Central)  │               │
└─────────────┘               │
       │                      │
       │ 1:N                  │ 1:1
       ├──────────────────────┴─────────┐
       │                                 │
       ▼                                 ▼
┌─────────────┐                   ┌──────────────┐
│   roadmap   │                   │subscriptions │
└─────────────┘                   └──────────────┘
       │
       │ 1:N
       ▼
┌─────────────┐      ┌─────────────┐      ┌─────────────┐
│ discussions │      │    chats    │      │   mentors   │
└─────────────┘      └─────────────┘      └─────────────┘
       │                                          │
       │ 1:N                                      │ 1:N
       ▼                                          ▼
┌─────────────┐                           ┌─────────────┐
│  comments   │                           │ jobs_cache  │
└─────────────┘                           └─────────────┘
```

## Relationship Details

### One-to-Many Relationships

| Parent Table | Child Table | Foreign Key | Cardinality | Description |
|--------------|-------------|-------------|-------------|-------------|
| users | roadmap | user_id | 1:N | One user creates multiple roadmaps |
| users | discussions | authorId | 1:N | One user creates multiple discussions |
| users | comments | authorId | 1:N | One user writes multiple comments |
| users | chats | user_id | 1:N | One user has multiple chat sessions |
| users | mentors | user_id | 1:N | One user gets multiple mentor matches |
| users | jobs_cache | user_id | 1:N | One user has multiple job caches |

### One-to-One Relationships

| Table 1 | Table 2 | Foreign Key | Description |
|---------|---------|-------------|-------------|
| users | subscriptions | user_id | One user has one active subscription |

### Standalone Collections

| Collection | Description |
|------------|-------------|
| resources | No direct relationships (general resource library) |
| scraping_jobs | No direct relationships (background job tracking) |
| projects | File-based storage, conceptual link to roadmap phases |

## Index Summary

| Collection | Index Type | Fields | Purpose |
|------------|------------|--------|---------|
| **users** | UNIQUE | email | Fast user lookup and authentication |
| **users** | SPARSE UNIQUE | googleId, googleEmail, githubId, etc. | OAuth authentication |
| **roadmap** | UNIQUE | roadmap_id | User-generated roadmap identification |
| **roadmap** | INDEX | domain, source, user_id | Fast filtering and user roadmap queries |
| **roadmap** | COMPOUND | {user_id, source} | Efficient user-specific roadmap queries |
| **discussions** | FOREIGN KEY | authorId | Link to users collection |
| **subscriptions** | INDEX | user_id | Fast subscription lookup |
| **resources** | UNIQUE | id | Resource identification |
| **resources** | INDEX | type, difficulty, domain, skill, isActive | Multi-criteria filtering |
| **resources** | COMPOUND | {domain, skill}, {type, difficulty} | Optimized resource search |
| **scraping_jobs** | UNIQUE | id | Job identification |
| **scraping_jobs** | INDEX | source, status | Job monitoring and filtering |
| **scraping_jobs** | COMPOUND | {status, startedAt}, {source, status} | Efficient job tracking |
| **mentors** | UNIQUE | profile_url | Prevent duplicate mentor profiles |
| **mentors** | INDEX | user_id | User-specific mentor queries |
| **mentors** | COMPOUND | {user_id, profile_url} | Optimized mentor lookups |
| **chats** | UNIQUE COMPOUND | {user_id, chat_id} | Prevent duplicate chats |
| **chats** | INDEX | last_message_at (DESC) | Sort recent conversations |
| **jobs_cache** | INDEX | user_id | User-specific job caches |
| **jobs_cache** | TTL INDEX | expires_at | Automatic cache cleanup (6 hours) |
| **jobs_cache** | COMPOUND | {user_id, query} | Efficient cache retrieval |

---

## Data Size Estimates

| Collection | Estimated Records | Average Size | Total Size |
|------------|------------------|--------------|------------|
| users | 1,000 - 10,000 | 2 KB | 2-20 MB |
| roadmap | 810 + user_generated | 5 KB | 4-50 MB |
| discussions | 100 - 1,000 | 3 KB | 0.3-3 MB |
| subscriptions | 1,000 - 10,000 | 0.5 KB | 0.5-5 MB |
| resources | 1,000 - 10,000 | 1 KB | 1-10 MB |
| scraping_jobs | 100 - 1,000 | 2 KB | 0.2-2 MB |
| mentors | 1,000 - 10,000 | 1 KB | 1-10 MB |
| chats | 5,000 - 50,000 | 5 KB | 25-250 MB |
| jobs_cache | 1,000 - 5,000 | 3 KB | 3-15 MB |

**Total Estimated Database Size:** 37-365 MB (depending on user base)

---

## Backup & Maintenance

### Recommended Backup Strategy
- **Full backup**: Daily at 2:00 AM
- **Incremental backup**: Every 6 hours
- **Retention**: 30 days
- **Cloud backup**: Enabled

### Maintenance Tasks
- **Index optimization**: Weekly
- **Expired cache cleanup**: jobs_cache (automatic TTL)
- **Orphaned document cleanup**: Monthly
- **Analytics aggregation**: Daily

---

## Security Considerations

### Authentication & Authorization
- Passwords hashed using bcrypt (salt rounds: 12)
- OAuth tokens not stored in database
- Session tokens stored securely (JWT)

### Data Privacy
- User emails are lowercase and trimmed
- Sensitive data encrypted at rest
- PII (Personally Identifiable Information) access logged

### API Rate Limiting
- Groq API: Rate limited by service
- Razorpay API: Rate limited by service
- Internal APIs: Rate limiting middleware applied

---

## MongoDB Configuration

### Connection String
```
mongodb://localhost:27017/pathwise
```

### Recommended Settings
```javascript
{
  maxPoolSize: 10,
  minPoolSize: 2,
  serverSelectionTimeoutMS: 5000,
  socketTimeoutMS: 45000,
  family: 4
}
```

### Write Concern
```javascript
{
  w: 'majority',
  j: true,
  wtimeout: 5000
}
```

### Read Preference
```javascript
{
  readPreference: 'primaryPreferred'
}
```

---

## Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2024-01-15 | Initial database design documentation |
| 1.1 | 2024-01-20 | Added subscriptions and payment collections |
| 1.2 | 2024-02-01 | Added mentors and jobs_cache collections |
| 1.3 | 2024-02-15 | Added chats collection for chatbot service |

---

**Document Created:** October 21, 2025  
**Last Updated:** October 21, 2025  
**Author:** PathWise Development Team

