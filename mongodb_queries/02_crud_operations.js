// ============================================
// MongoDB Query 2: CRUD Operations
// Create, Read, Update, Delete Examples
// ============================================

// ─── CREATE OPERATIONS ───

// 1. Insert Single Document
db.user_activity_logs.insertOne({
    customer_id: 999,
    member_id: 9999,
    timestamp: new Date(),
    event_type: "page_view",
    page_url: "/dashboard",
    session_duration_sec: 300,
    browser: "Chrome",
    os: "Windows 11",
    device_type: "desktop",
    timezone: "America/New_York",
    ip_address: "192.168.1.100"
});

// 2. Insert Multiple Documents (Bulk)
db.nps_survey_responses.insertMany([
    {
        customer_id: 100,
        member_id: 1001,
        survey_date: new Date(),
        nps_score: 9,
        feedback: "Great product, easy to use!",
        category: "Promoter"
    },
    {
        customer_id: 101,
        member_id: 1002,
        survey_date: new Date(),
        nps_score: 7,
        feedback: "Good but could be faster",
        category: "Passive"
    },
    {
        customer_id: 102,
        member_id: 1003,
        survey_date: new Date(),
        nps_score: 4,
        feedback: "Too expensive for features offered",
        category: "Detractor"
    }
]);

// 3. Insert with Validation
db.createCollection("support_feedback", {
    validator: {
        $jsonSchema: {
            bsonType: "object",
            required: ["customer_id", "rating", "created_at"],
            properties: {
                customer_id: {
                    bsonType: "int",
                    description: "Customer ID is required"
                },
                rating: {
                    bsonType: "int",
                    minimum: 1,
                    maximum: 5,
                    description: "Rating must be 1-5"
                },
                feedback_text: {
                    bsonType: "string",
                    maxLength: 1000
                },
                created_at: {
                    bsonType: "date"
                }
            }
        }
    }
});

// ─── READ OPERATIONS ───

// 4. Find with Multiple Conditions
db.user_activity_logs.find({
    customer_id: { $in: [100, 101, 102] },
    event_type: "page_view",
    session_duration_sec: { $gte: 60 }
}).sort({ timestamp: -1 }).limit(10);

// 5. Find with Projection (Select specific fields)
db.user_activity_logs.find(
    { event_type: "feature_click" },
    {
        _id: 0,
        customer_id: 1,
        feature: 1,
        timestamp: 1,
        device_type: 1
    }
).limit(20);

// 6. Find with Text Search (requires text index)
// First create index: db.nps_survey_responses.createIndex({ feedback: "text" })
db.nps_survey_responses.find({
    $text: { $search: "slow performance issues" }
}, {
    score: { $meta: "textScore" }
}).sort({ score: { $meta: "textScore" } });

// 7. Find with Array Operations
db.user_activity_logs.find({
    $or: [
        { browser: { $in: ["Chrome", "Firefox"] } },
        { device_type: "mobile" }
    ]
}).count();

// 8. Distinct Values
db.user_activity_logs.distinct("event_type");
db.user_activity_logs.distinct("browser", { device_type: "mobile" });

// ─── UPDATE OPERATIONS ───

// 9. Update Single Document
db.user_activity_logs.updateOne(
    { customer_id: 999, member_id: 9999 },
    {
        $set: {
            event_type: "feature_click",
            feature: "ai_assistant",
            updated_at: new Date()
        },
        $inc: { session_duration_sec: 60 }
    }
);

// 10. Update Multiple Documents
db.user_activity_logs.updateMany(
    {
        timestamp: { $lt: new Date("2023-01-01") },
        timezone: { $exists: false }
    },
    {
        $set: { timezone: "UTC", data_quality: "legacy" }
    }
);

// 11. Upsert (Insert if not exists)
db.customer_preferences.updateOne(
    { customer_id: 500 },
    {
        $set: {
            theme: "dark",
            language: "en",
            notifications_enabled: true,
            updated_at: new Date()
        },
        $setOnInsert: {
            created_at: new Date()
        }
    },
    { upsert: true }
);

// 12. Update with Array Operations
db.customer_preferences.updateOne(
    { customer_id: 500 },
    {
        $push: {
            favorite_features: "advanced_reports"
        },
        $addToSet: {
            tags: { $each: ["power_user", "enterprise"] }
        }
    }
);

// 13. Rename Field Across Collection
db.user_activity_logs.updateMany(
    { userId: { $exists: true } },
    {
        $rename: { "userId": "member_id" }
    }
);

// ─── DELETE OPERATIONS ───

// 14. Delete Single Document
db.user_activity_logs.deleteOne({
    customer_id: 999,
    member_id: 9999
});

// 15. Delete Multiple Documents
db.user_activity_logs.deleteMany({
    timestamp: { $lt: new Date("2022-01-01") }
});

// 16. Delete with Complex Conditions
db.nps_survey_responses.deleteMany({
    $and: [
        { nps_score: { $lt: 3 } },
        { feedback: { $exists: false } },
        { survey_date: { $lt: new Date("2023-06-01") } }
    ]
});

// ─── BULK WRITE OPERATIONS ───

// 17. Bulk Write (Mixed Operations)
db.user_activity_logs.bulkWrite([
    {
        insertOne: {
            document: {
                customer_id: 1000,
                member_id: 10001,
                timestamp: new Date(),
                event_type: "signup",
                page_url: "/register"
            }
        }
    },
    {
        updateOne: {
            filter: { customer_id: 100 },
            update: { $set: { last_seen: new Date() } }
        }
    },
    {
        updateMany: {
            filter: { event_type: "login" },
            update: { $inc: { login_count: 1 } }
        }
    },
    {
        deleteOne: {
            filter: { customer_id: 0, event_type: "test" }
        }
    }
], { ordered: false });

// ─── INDEX OPERATIONS ───

// 18. Create Indexes for Performance
db.user_activity_logs.createIndex({ customer_id: 1, timestamp: -1 });
db.user_activity_logs.createIndex({ event_type: 1 });
db.user_activity_logs.createIndex({ timestamp: 1 }, { expireAfterSeconds: 31536000 }); // TTL: 1 year

db.nps_survey_responses.createIndex({ customer_id: 1 });
db.nps_survey_responses.createIndex({ nps_score: 1 });
db.nps_survey_responses.createIndex({ feedback: "text" });

// 19. List All Indexes
db.user_activity_logs.getIndexes();

// 20. Drop Index
// db.user_activity_logs.dropIndex("event_type_1");
