// ============================================
// MongoDB Query 3: Advanced Data Analysis
// Benchmarks, Cohort Retention, Pareto Analysis
// ============================================

// 1. Industry Benchmark Analysis
db.user_activity_logs.aggregate([
    {
        $lookup: {
            from: "customers",
            localField: "customer_id",
            foreignField: "customer_id",
            as: "customer_info"
        }
    },
    {
        $unwind: { path: "$customer_info", preserveNullAndEmptyArrays: false }
    },
    {
        $group: {
            _id: "$customer_info.industry",
            total_events: { $sum: 1 },
            unique_customers: { $addToSet: "$customer_id" },
            avg_session_duration: { $avg: "$session_duration_sec" },
            event_types: { $addToSet: "$event_type" }
        }
    },
    {
        $project: {
            industry: "$_id",
            total_events: 1,
            customer_count: { $size: "$unique_customers" },
            events_per_customer: {
                $round: [{ $divide: ["$total_events", { $size: "$unique_customers" }] }, 2]
            },
            avg_session_minutes: {
                $round: [{ $divide: ["$avg_session_duration", 60] }, 1]
            },
            engagement_diversity: { $size: "$event_types" }
        }
    },
    {
        $sort: { events_per_customer: -1 }
    }
]);

// 2. Cohort Retention Analysis
db.user_activity_logs.aggregate([
    {
        $match: {
            timestamp: { $type: "date" }
        }
    },
    {
        $group: {
            _id: "$customer_id",
            first_activity: { $min: "$timestamp" },
            all_months: {
                $addToSet: {
                    $dateToString: { format: "%Y-%m", date: "$timestamp" }
                }
            }
        }
    },
    {
        $project: {
            customer_id: "$_id",
            cohort_month: {
                $dateToString: { format: "%Y-%m", date: "$first_activity" }
            },
            months_active: { $size: "$all_months" },
            active_months: "$all_months"
        }
    },
    {
        $group: {
            _id: "$cohort_month",
            cohort_size: { $sum: 1 },
            avg_months_retained: { $avg: "$months_active" },
            customers: { $push: "$customer_id" }
        }
    },
    {
        $sort: { _id: -1 }
    },
    {
        $limit: 12
    }
]);

// 3. Pareto Analysis (80/20 Rule) - Top Customers by Activity
db.user_activity_logs.aggregate([
    {
        $group: {
            _id: "$customer_id",
            total_events: { $sum: 1 },
            total_session_time: { $sum: "$session_duration_sec" }
        }
    },
    {
        $sort: { total_events: -1 }
    },
    {
        $group: {
            _id: null,
            customers: {
                $push: {
                    customer_id: "$_id",
                    events: "$total_events",
                    session_time: "$total_session_time"
                }
            },
            total_all_events: { $sum: "$total_events" }
        }
    },
    {
        $unwind: {
            path: "$customers",
            includeArrayIndex: "rank"
        }
    },
    {
        $project: {
            _id: 0,
            rank: { $add: ["$rank", 1] },
            customer_id: "$customers.customer_id",
            events: "$customers.events",
            session_time_hours: {
                $round: [{ $divide: ["$customers.session_time", 3600] }, 1]
            },
            pct_of_total: {
                $round: [
                    { $multiply: [{ $divide: ["$customers.events", "$total_all_events"] }, 100] },
                    2
                ]
            }
        }
    },
    {
        $limit: 20
    }
]);

// 4. Customer Journey Mapping
db.onboarding_events.aggregate([
    {
        $sort: { customer_id: 1, timestamp: 1 }
    },
    {
        $group: {
            _id: "$customer_id",
            journey: {
                $push: {
                    step: "$step_name",
                    timestamp: "$timestamp",
                    completed: "$completed"
                }
            },
            total_steps: { $sum: 1 },
            completed_steps: {
                $sum: { $cond: ["$completed", 1, 0] }
            }
        }
    },
    {
        $project: {
            customer_id: "$_id",
            journey_steps: "$journey",
            total_steps: 1,
            completed_steps: 1,
            completion_rate: {
                $round: [
                    { $multiply: [{ $divide: ["$completed_steps", "$total_steps"] }, 100] },
                    1
                ]
            }
        }
    },
    {
        $match: {
            completion_rate: { $lt: 100 }
        }
    },
    {
        $sort: { completion_rate: 1 }
    },
    {
        $limit: 20
    }
]);

// 5. Data Quality Analysis - Inconsistent Records
db.user_activity_logs.aggregate([
    {
        $facet: {
            "timestamp_issues": [
                {
                    $match: {
                        timestamp: { $not: { $type: "date" } }
                    }
                },
                { $count: "count" }
            ],
            "missing_customer_id": [
                {
                    $match: {
                        $or: [
                            { customer_id: { $exists: false } },
                            { customerId: { $exists: true } }
                        ]
                    }
                },
                { $count: "count" }
            ],
            "inconsistent_user_id": [
                {
                    $match: {
                        $or: [
                            { userId: { $exists: true } },
                            { userID: { $exists: true } }
                        ]
                    }
                },
                { $count: "count" }
            ],
            "missing_session_duration": [
                {
                    $match: {
                        session_duration_sec: { $exists: false }
                    }
                },
                { $count: "count" }
            ],
            "total_documents": [
                { $count: "count" }
            ]
        }
    }
]);

// 6. Time-Based Engagement Patterns
db.user_activity_logs.aggregate([
    {
        $match: {
            timestamp: { $type: "date" }
        }
    },
    {
        $group: {
            _id: {
                customer_id: "$customer_id",
                week: { $isoWeek: "$timestamp" },
                year: { $isoWeekYear: "$timestamp" }
            },
            weekly_events: { $sum: 1 },
            weekly_session_time: { $sum: "$session_duration_sec" },
            event_types: { $addToSet: "$event_type" }
        }
    },
    {
        $group: {
            _id: "$_id.customer_id",
            weeks_active: { $sum: 1 },
            total_events: { $sum: "$weekly_events" },
            avg_weekly_events: { $avg: "$weekly_events" },
            avg_weekly_session_hours: {
                $avg: { $divide: ["$weekly_session_time", 3600] }
            }
        }
    },
    {
        $match: {
            weeks_active: { $gte: 4 }
        }
    },
    {
        $project: {
            customer_id: "$_id",
            weeks_active: 1,
            total_events: 1,
            avg_weekly_events: { $round: ["$avg_weekly_events", 1] },
            avg_weekly_session_hours: { $round: ["$avg_weekly_session_hours", 2] },
            engagement_score: {
                $round: [
                    {
                        $add: [
                            { $multiply: ["$avg_weekly_events", 2] },
                            { $multiply: ["$avg_weekly_session_hours", 5] }
                        ]
                    },
                    0
                ]
            }
        }
    },
    {
        $sort: { engagement_score: -1 }
    },
    {
        $limit: 25
    }
]);

// 7. Referrer Analysis
db.user_activity_logs.aggregate([
    {
        $match: {
            referrer: { $exists: true, $ne: "", $ne: null }
        }
    },
    {
        $group: {
            _id: "$referrer",
            visits: { $sum: 1 },
            unique_customers: { $addToSet: "$customer_id" },
            avg_session: { $avg: "$session_duration_sec" },
            pages_visited: { $addToSet: "$page_url" }
        }
    },
    {
        $project: {
            referrer: "$_id",
            visits: 1,
            unique_customers: { $size: "$unique_customers" },
            avg_session_minutes: { $round: [{ $divide: ["$avg_session", 60] }, 1] },
            pages_reached: { $size: "$pages_visited" }
        }
    },
    {
        $sort: { visits: -1 }
    }
]);

// 8. Customer Segmentation by Behavior
db.user_activity_logs.aggregate([
    {
        $group: {
            _id: "$customer_id",
            total_events: { $sum: 1 },
            total_session_time: { $sum: "$session_duration_sec" },
            unique_features: { $addToSet: "$feature" },
            devices_used: { $addToSet: "$device_type" },
            first_seen: { $min: "$timestamp" },
            last_seen: { $max: "$timestamp" }
        }
    },
    {
        $project: {
            customer_id: "$_id",
            total_events: 1,
            session_hours: { $round: [{ $divide: ["$total_session_time", 3600] }, 1] },
            features_explored: {
                $size: {
                    $filter: {
                        input: "$unique_features",
                        as: "f",
                        cond: { $ne: ["$$f", null] }
                    }
                }
            },
            devices_count: { $size: "$devices_used" },
            segment: {
                $switch: {
                    branches: [
                        {
                            case: {
                                $and: [
                                    { $gte: ["$total_events", 100] },
                                    { $gte: ["$total_session_time", 36000] }
                                ]
                            },
                            then: "Power User"
                        },
                        {
                            case: {
                                $and: [
                                    { $gte: ["$total_events", 50] },
                                    { $gte: ["$total_session_time", 18000] }
                                ]
                            },
                            then: "Regular User"
                        },
                        {
                            case: { $gte: ["$total_events", 10] },
                            then: "Casual User"
                        }
                    ],
                    default: "New/Inactive"
                }
            }
        }
    },
    {
        $group: {
            _id: "$segment",
            customer_count: { $sum: 1 },
            avg_events: { $avg: "$total_events" },
            avg_session_hours: { $avg: "$session_hours" },
            avg_features: { $avg: "$features_explored" }
        }
    },
    {
        $sort: { customer_count: -1 }
    }
]);
