// ============================================
// MongoDB Query 1: Aggregation Pipelines
// Revenue Analysis, Monthly Trends, Health Scores
// ============================================

// 1. Event Type Distribution with Revenue Impact
db.user_activity_logs.aggregate([
    {
        $match: {
            timestamp: { $exists: true }
        }
    },
    {
        $group: {
            _id: "$event_type",
            total_events: { $sum: 1 },
            unique_customers: { $addToSet: "$customer_id" },
            avg_session_duration: { $avg: "$session_duration_sec" },
            devices: { $addToSet: "$device_type" }
        }
    },
    {
        $project: {
            event_type: "$_id",
            total_events: 1,
            unique_customer_count: { $size: "$unique_customers" },
            avg_session_duration: { $round: ["$avg_session_duration", 0] },
            device_types: "$devices"
        }
    },
    {
        $sort: { total_events: -1 }
    },
    {
        $limit: 15
    }
]);

// 2. Monthly Activity Trends
db.user_activity_logs.aggregate([
    {
        $match: {
            timestamp: { $type: "date" }
        }
    },
    {
        $group: {
            _id: {
                year: { $year: "$timestamp" },
                month: { $month: "$timestamp" }
            },
            total_events: { $sum: 1 },
            unique_users: { $addToSet: "$member_id" },
            unique_customers: { $addToSet: "$customer_id" },
            avg_session: { $avg: "$session_duration_sec" }
        }
    },
    {
        $project: {
            _id: 0,
            year: "$_id.year",
            month: "$_id.month",
            total_events: 1,
            unique_users: { $size: "$unique_users" },
            unique_customers: { $size: "$unique_customers" },
            avg_session_seconds: { $round: ["$avg_session", 0] }
        }
    },
    {
        $sort: { year: -1, month: -1 }
    },
    {
        $limit: 12
    }
]);

// 3. NPS Survey Analysis
db.nps_survey_responses.aggregate([
    {
        $facet: {
            "score_distribution": [
                {
                    $group: {
                        _id: "$nps_score",
                        count: { $sum: 1 }
                    }
                },
                { $sort: { _id: 1 } }
            ],
            "category_breakdown": [
                {
                    $group: {
                        _id: {
                            $switch: {
                                branches: [
                                    { case: { $gte: ["$nps_score", 9] }, then: "Promoters" },
                                    { case: { $gte: ["$nps_score", 7] }, then: "Passives" }
                                ],
                                default: "Detractors"
                            }
                        },
                        count: { $sum: 1 },
                        avg_score: { $avg: "$nps_score" }
                    }
                }
            ],
            "overall_stats": [
                {
                    $group: {
                        _id: null,
                        total_responses: { $sum: 1 },
                        avg_score: { $avg: "$nps_score" },
                        min_score: { $min: "$nps_score" },
                        max_score: { $max: "$nps_score" }
                    }
                }
            ]
        }
    }
]);

// 4. Feature Usage Analysis
db.user_activity_logs.aggregate([
    {
        $match: {
            feature: { $exists: true, $ne: null }
        }
    },
    {
        $group: {
            _id: "$feature",
            usage_count: { $sum: 1 },
            unique_users: { $addToSet: "$member_id" },
            unique_customers: { $addToSet: "$customer_id" }
        }
    },
    {
        $project: {
            feature: "$_id",
            usage_count: 1,
            unique_users: { $size: "$unique_users" },
            unique_customers: { $size: "$unique_customers" },
            avg_usage_per_customer: {
                $round: [{ $divide: ["$usage_count", { $size: "$unique_customers" }] }, 2]
            }
        }
    },
    {
        $sort: { usage_count: -1 }
    }
]);

// 5. Customer Engagement Funnel
db.onboarding_events.aggregate([
    {
        $group: {
            _id: "$customer_id",
            steps_completed: { $addToSet: "$step_name" },
            first_event: { $min: "$timestamp" },
            last_event: { $max: "$timestamp" }
        }
    },
    {
        $project: {
            customer_id: "$_id",
            steps_count: { $size: "$steps_completed" },
            steps_completed: 1,
            days_to_complete: {
                $divide: [
                    { $subtract: ["$last_event", "$first_event"] },
                    86400000 // ms in a day
                ]
            }
        }
    },
    {
        $group: {
            _id: "$steps_count",
            customer_count: { $sum: 1 },
            avg_days_to_reach: { $avg: "$days_to_complete" }
        }
    },
    {
        $sort: { _id: 1 }
    }
]);

// 6. Device and Browser Analytics
db.user_activity_logs.aggregate([
    {
        $match: {
            browser: { $exists: true },
            device_type: { $exists: true }
        }
    },
    {
        $group: {
            _id: {
                browser: "$browser",
                device: "$device_type",
                os: "$os"
            },
            sessions: { $sum: 1 },
            avg_duration: { $avg: "$session_duration_sec" }
        }
    },
    {
        $project: {
            _id: 0,
            browser: "$_id.browser",
            device: "$_id.device",
            os: "$_id.os",
            sessions: 1,
            avg_duration_min: { $round: [{ $divide: ["$avg_duration", 60] }, 1] }
        }
    },
    {
        $sort: { sessions: -1 }
    },
    {
        $limit: 20
    }
]);

// 7. Hourly Activity Heatmap Data
db.user_activity_logs.aggregate([
    {
        $match: {
            timestamp: { $type: "date" }
        }
    },
    {
        $group: {
            _id: {
                hour: { $hour: "$timestamp" },
                dayOfWeek: { $dayOfWeek: "$timestamp" }
            },
            event_count: { $sum: 1 }
        }
    },
    {
        $project: {
            _id: 0,
            hour: "$_id.hour",
            day_of_week: "$_id.dayOfWeek",
            event_count: 1
        }
    },
    {
        $sort: { day_of_week: 1, hour: 1 }
    }
]);

// 8. Page URL Traffic Analysis
db.user_activity_logs.aggregate([
    {
        $group: {
            _id: "$page_url",
            page_views: { $sum: 1 },
            unique_visitors: { $addToSet: "$member_id" },
            avg_session: { $avg: "$session_duration_sec" },
            event_types: { $addToSet: "$event_type" }
        }
    },
    {
        $project: {
            page: "$_id",
            page_views: 1,
            unique_visitors: { $size: "$unique_visitors" },
            avg_session_min: { $round: [{ $divide: ["$avg_session", 60] }, 1] },
            interaction_types: "$event_types"
        }
    },
    {
        $sort: { page_views: -1 }
    },
    {
        $limit: 10
    }
]);
