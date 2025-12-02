# CHAPTER II - SYSTEM DEVELOPMENT PROCESS
## PART 2: System Modeling (Object-Oriented Approach)

## 2.3 System Modeling

The Skill Barter Platform follows an **Object-Oriented** approach for system modeling. This section presents the various UML diagrams used to model the system.

### 2.3.1 Data Modeling - Entity Relationship (ER) Diagram

```
┌─────────────────┐
│      User       │
├─────────────────┤
│ PK: id          │
│    username     │
│    email        │
│    password     │
│    first_name   │
│    last_name    │
│    date_joined  │
└────────┬────────┘
         │ 1
         │
         │ 1
┌────────▼────────────────┐
│    UserProfile          │
├─────────────────────────┤
│ PK: id                  │
│ FK: user_id (User)      │
│     bio                 │
│     location            │
│     latitude            │
│     longitude           │
│     profile_picture     │
│     created_at          │
│     updated_at          │
└────┬──────────┬─────────┘
     │ M        │ M
     │          │
     │ M        │ M
┌────▼──────┐   │
│   Skill   │   │
├───────────┤   │
│ PK: id    │   │
│    name   │◄──┘
│  category │
│description│
└───────────┘

┌─────────────────────────┐
│        Follow           │
├─────────────────────────┤
│ PK: id                  │
│ FK: follower_id (User)  │
│ FK: followed_id (User)  │
│     created_at          │
└─────────────────────────┘

┌─────────────────────────┐
│         Match           │
├─────────────────────────┤
│ PK: id                  │
│ FK: sender_id (User)    │
│ FK: receiver_id (User)  │
│     status              │
│     message             │
│     created_at          │
│     updated_at          │
└─────────────────────────┘

┌──────────────────────────┐
│     Conversation         │
├──────────────────────────┤
│ PK: id                   │
│ FK: participant1_id      │
│ FK: participant2_id      │
│     created_at           │
│     updated_at           │
└────────┬─────────────────┘
         │ 1
         │
         │ M
┌────────▼─────────────────┐
│       Message            │
├──────────────────────────┤
│ PK: id                   │
│ FK: conversation_id      │
│ FK: sender_id (User)     │
│     content              │
│     message_type         │
│     attachment           │
│     is_read              │
│     is_deleted           │
│     is_edited            │
│     edited_at            │
│     created_at           │
└──────────────────────────┘

┌──────────────────────────┐
│     Notification         │
├──────────────────────────┤
│ PK: id                   │
│ FK: recipient_id (User)  │
│ FK: sender_id (User)     │
│     notification_type    │
│     title                │
│     message              │
│     link                 │
│     is_read              │
│     created_at           │
└──────────────────────────┘

┌──────────────────────────┐
│     SkillRequest         │
├──────────────────────────┤
│ PK: id                   │
│ FK: requested_by (User)  │
│ FK: reviewed_by (User)   │
│     skill_name           │
│     category             │
│     description          │
│     status               │
│     admin_notes          │
│     created_at           │
│     updated_at           │
└──────────────────────────┘
```

**Relationships:**
- User (1) ←→ (1) UserProfile
- UserProfile (M) ←→ (M) Skill [skills_to_learn]
- UserProfile (M) ←→ (M) Skill [skills_to_teach]
- User (M) ←→ (M) User [Follow: follower → followed]
- User (M) ←→ (M) User [Match: sender → receiver]
- Conversation (1) ←→ (M) Message
- User (1) ←→ (M) Notification [as recipient]
- User (1) ←→ (M) SkillRequest [as requester]

### 2.3.2 Class Diagram

```
┌──────────────────────────────────────┐
│            Skill                     │
├──────────────────────────────────────┤
│ - id: Integer                        │
│ - name: String                       │
│ - category: String                   │
│ - description: Text                  │
├──────────────────────────────────────┤
│ + __str__(): String                  │
└──────────────────────────────────────┘

┌──────────────────────────────────────┐
│          UserProfile                 │
├──────────────────────────────────────┤
│ - id: Integer                        │
│ - user: ForeignKey(User)             │
│ - bio: Text                          │
│ - location: String                   │
│ - latitude: Decimal                  │
│ - longitude: Decimal                 │
│ - profile_picture: ImageField        │
│ - skills_to_learn: ManyToMany(Skill) │
│ - skills_to_teach: ManyToMany(Skill) │
│ - created_at: DateTime               │
│ - updated_at: DateTime               │
├──────────────────────────────────────┤
│ + get_distance_to(profile): Float   │
│ + get_matching_users(): QuerySet    │
│ + __str__(): String                  │
└──────────────────────────────────────┘

┌──────────────────────────────────────┐
│            Follow                    │
├──────────────────────────────────────┤
│ - id: Integer                        │
│ - follower: ForeignKey(User)         │
│ - followed: ForeignKey(User)         │
│ - created_at: DateTime               │
├──────────────────────────────────────┤
│ + __str__(): String                  │
└──────────────────────────────────────┘

┌──────────────────────────────────────┐
│            Match                     │
├──────────────────────────────────────┤
│ - id: Integer                        │
│ - sender: ForeignKey(User)           │
│ - receiver: ForeignKey(User)         │
│ - status: String                     │
│ - message: Text                      │
│ - created_at: DateTime               │
│ - updated_at: DateTime               │
├──────────────────────────────────────┤
│ + accept(): void                     │
│ + reject(): void                     │
│ + __str__(): String                  │
└──────────────────────────────────────┘

┌──────────────────────────────────────┐
│         Conversation                 │
├──────────────────────────────────────┤
│ - id: Integer                        │
│ - participant1: ForeignKey(User)     │
│ - participant2: ForeignKey(User)     │
│ - created_at: DateTime               │
│ - updated_at: DateTime               │
├──────────────────────────────────────┤
│ + get_or_create_conversation(): Conv │
│ + get_other_participant(user): User  │
│ + is_participant(user): Boolean      │
│ + can_message(): Boolean             │
│ + __str__(): String                  │
└──────────────────────────────────────┘

┌──────────────────────────────────────┐
│           Message                    │
├──────────────────────────────────────┤
│ - id: Integer                        │
│ - conversation: ForeignKey(Conv)     │
│ - sender: ForeignKey(User)           │
│ - content: Text                      │
│ - message_type: String               │
│ - attachment: FileField              │
│ - is_read: Boolean                   │
│ - is_deleted: Boolean                │
│ - is_edited: Boolean                 │
│ - edited_at: DateTime                │
│ - created_at: DateTime               │
├──────────────────────────────────────┤
│ + mark_as_read(): void               │
│ + soft_delete(): void                │
│ + edit_content(content): void        │
│ + __str__(): String                  │
└──────────────────────────────────────┘

┌──────────────────────────────────────┐
│         Notification                 │
├──────────────────────────────────────┤
│ - id: Integer                        │
│ - recipient: ForeignKey(User)        │
│ - sender: ForeignKey(User)           │
│ - notification_type: String          │
│ - title: String                      │
│ - message: Text                      │
│ - link: String                       │
│ - is_read: Boolean                   │
│ - created_at: DateTime               │
├──────────────────────────────────────┤
│ + mark_as_read(): void               │
│ + create_follow_notification(): Notif│
│ + create_message_notification(): Not │
│ + __str__(): String                  │
└──────────────────────────────────────┘
```

### 2.3.3 Dynamic Modeling - Sequence Diagrams

#### Sequence Diagram 1: User Registration and Profile Setup

```
User          WebInterface      AuthSystem      Database      UserProfile
 │                 │                 │              │              │
 │──Register──────>│                 │              │              │
 │                 │──Validate──────>│              │              │
 │                 │                 │──Create User─>│              │
 │                 │                 │<─User Created─│              │
 │                 │                 │──Create Profile─────────────>│
 │                 │                 │<─Profile Created──────────────│
 │                 │<─Success────────│              │              │
 │<─Redirect Login─│                 │              │              │
 │                 │                 │              │              │
 │──Login─────────>│                 │              │              │
 │                 │──Authenticate──>│              │              │
 │                 │                 │──Verify──────>│              │
 │                 │                 │<─User Valid──│              │
 │                 │<─JWT Token──────│              │              │
 │<─Dashboard─────│                 │              │              │
```

#### Sequence Diagram 2: Matching and Match Request Flow

```
User A      ExploreView    MatchingAlgo    Database    User B    Notification
 │              │               │             │          │            │
 │──View Explore>│               │             │          │            │
 │              │──Get Skills──>│             │          │            │
 │              │               │──Query Match>│          │            │
 │              │               │<─Match List──│          │            │
 │              │<─Display─────│             │          │            │
 │<─Match List──│               │             │          │            │
 │              │               │             │          │            │
 │──Send Request>│               │             │          │            │
 │              │──Create Match────────────────>│          │            │
 │              │──Send Notification──────────────────────>│            │
 │              │                             │          │──Notify────>│
 │              │<─Success─────│             │          │            │
 │<─Confirmed───│               │             │          │            │
 │              │               │             │          │            │
 │              │               │             │<─Accept──│            │
 │              │               │             │──Update──>│            │
 │              │               │             │──Create Follows──────>│
 │<─Notification────────────────────────────────────────────────────│
```

#### Sequence Diagram 3: Messaging Between Matched Users

```
User A    MessageView   Conversation   Database   User B   Notification
 │            │             │            │          │           │
 │──Open Chat>│             │            │          │           │
 │            │──Get/Create>│            │          │           │
 │            │             │──Check Match>│          │           │
 │            │             │<─Verified───│          │           │
 │            │<─Load Messages──────────│          │           │
 │<─Display───│             │            │          │           │
 │            │             │            │          │           │
 │──Send Msg─>│             │            │          │           │
 │            │──Validate──>│            │          │           │
 │            │             │──Save Msg──>│          │           │
 │            │             │──Notify────────────────>│           │
 │            │             │                        │──Alert───>│
 │            │<─Success────│            │          │           │
 │<─Delivered─│             │            │          │           │
 │            │             │            │          │           │
 │            │             │            │<─Read────│           │
 │            │             │            │──Mark Read>│           │
 │<─Read Receipt────────────────────────│          │           │
```

### 2.3.4 Dynamic Modeling - State Diagram

#### State Diagram: Match Request Lifecycle

```
                    ┌─────────────┐
                    │   Initial   │
                    └──────┬──────┘
                           │
                           │ User sends request
                           ▼
                    ┌─────────────┐
              ┌────►│   Pending   │◄────┐
              │     └──────┬──────┘     │
              │            │            │
              │            │            │
    Reject    │            │ Accept     │ Cancel
              │            │            │
              │            ▼            │
              │     ┌─────────────┐     │
              │     │  Accepted   │     │
              │     └─────────────┘     │
              │            │            │
              │            │            │
              │            │ Create     │
              │            │ Mutual     │
              │            │ Follows    │
              │            ▼            │
              │     ┌─────────────┐     │
              │     │   Active    │     │
              │     │  Matching   │     │
              │     └─────────────┘     │
              │                         │
              ▼                         │
       ┌─────────────┐                 │
       │  Rejected   │─────────────────┘
       └─────────────┘
              │
              │ Can send new request
              │ after 30 days
              ▼
       ┌─────────────┐
       │   Expired   │
       └─────────────┘
```

#### State Diagram: Message Status

```
       ┌─────────────┐
       │   Created   │
       └──────┬──────┘
              │
              │ Message sent
              ▼
       ┌─────────────┐
       │    Sent     │
       └──────┬──────┘
              │
              │ Recipient opens conversation
              ▼
       ┌─────────────┐
       │    Read     │
       └──────┬──────┘
              │
              ├──────────┬──────────┐
              │          │          │
              │ Edit     │ Delete   │ No action
              ▼          ▼          ▼
       ┌──────────┐ ┌─────────┐ ┌────────┐
       │  Edited  │ │ Deleted │ │ Active │
       └──────────┘ └─────────┘ └────────┘
```

### 2.3.5 Process Modeling - Activity Diagrams

#### Activity Diagram 1: User Exploration and Matching Process

```
        ┌─────────┐
        │  Start  │
        └────┬────┘
             │
             ▼
    ┌────────────────┐
    │ User logs in   │
    └────┬───────────┘
         │
         ▼
    ┌────────────────────┐
    │ Navigate to Explore│
    └────┬───────────────┘
         │
         ▼
    ┌─────────────────────┐      ┌──────────────┐
    │ Has skills selected?├─No──>│ Redirect to  │
    └────┬────────────────┘      │ Profile Setup│
         │ Yes                   └──────────────┘
         ▼
    ┌──────────────────────┐
    │ Run matching algorithm│
    └────┬─────────────────┘
         │
         ▼
    ┌──────────────────┐
    │ Display matches  │
    └────┬─────────────┘
         │
         ▼
    ┌──────────────────┐
    │ Filter by        │◄───────┐
    │ category?        │        │
    └────┬─────────────┘        │
         │                      │
         ├─Yes─>Apply Filter────┘
         │
         │ No
         ▼
    ┌──────────────────┐
    │ View user profile│
    └────┬─────────────┘
         │
         ▼
    ┌──────────────────┐      ┌──────────────┐
    │ Send match       ├─Yes─>│ Create match │
    │ request?         │      │ request      │
    └────┬─────────────┘      └──────┬───────┘
         │ No                        │
         │                           │
         │◄──────────────────────────┘
         ▼
    ┌──────────────────┐
    │ Continue         │
    │ exploring?       │
    └────┬─────────────┘
         │
         ├─Yes─>Back to Display
         │
         │ No
         ▼
    ┌─────────┐
    │   End   │
    └─────────┘
```

#### Activity Diagram 2: Message Exchange Process

```
        ┌─────────┐
        │  Start  │
        └────┬────┘
             │
             ▼
    ┌────────────────────┐
    │ Open conversation  │
    └────┬───────────────┘
         │
         ▼
    ┌──────────────────────┐      ┌──────────────┐
    │ Has accepted match?  ├─No──>│ Show error   │
    └────┬─────────────────┘      │ message      │
         │ Yes                    └──────────────┘
         ▼
    ┌──────────────────────┐
    │ Load message history │
    └────┬─────────────────┘
         │
         ▼
    ┌──────────────────────┐
    │ Mark messages as read│
    └────┬─────────────────┘
         │
         ▼
    ┌──────────────────────┐
    │ Compose message      │
    └────┬─────────────────┘
         │
         ▼
    ┌──────────────────────┐
    │ Attach file?         │
    └────┬─────────────────┘
         │
         ├─Yes─>Upload file
         │
         │ No
         ▼
    ┌──────────────────────┐
    │ Validate content     │
    └────┬─────────────────┘
         │
         ▼
    ┌──────────────────────┐      ┌──────────────┐
    │ Content valid?       ├─No──>│ Show error   │
    └────┬─────────────────┘      └──────────────┘
         │ Yes
         ▼
    ┌──────────────────────┐
    │ Send message         │
    └────┬─────────────────┘
         │
         ▼
    ┌──────────────────────┐
    │ Create notification  │
    └────┬─────────────────┘
         │
         ▼
    ┌──────────────────────┐
    │ Update conversation  │
    │ timestamp            │
    └────┬─────────────────┘
         │
         ▼
    ┌──────────────────────┐
    │ Display sent message │
    └────┬─────────────────┘
         │
         ▼
    ┌──────────────────────┐
    │ Send another?        │
    └────┬─────────────────┘
         │
         ├─Yes─>Back to Compose
         │
         │ No
         ▼
    ┌─────────┐
    │   End   │
    └─────────┘
```

---

*This section has presented comprehensive system modeling using object-oriented UML diagrams. The next section will detail the system design and architecture.*
