const streams = [
  {
    "seed": 21,
    "policy": "amount",
    "hits": 423,
    "false_alarms": 177,
    "captured": 156193.49,
    "fraud_total": 221326.46,
    "reviews": 600
  },
  {
    "seed": 21,
    "policy": "score",
    "hits": 554,
    "false_alarms": 46,
    "captured": 164423.26,
    "fraud_total": 221326.46,
    "reviews": 600
  },
  {
    "seed": 21,
    "policy": "value",
    "hits": 536,
    "false_alarms": 64,
    "captured": 171522.79,
    "fraud_total": 221326.46,
    "reviews": 600
  },
  {
    "seed": 22,
    "policy": "amount",
    "hits": 454,
    "false_alarms": 146,
    "captured": 173683.5,
    "fraud_total": 252662.70999999996,
    "reviews": 600
  },
  {
    "seed": 22,
    "policy": "score",
    "hits": 566,
    "false_alarms": 34,
    "captured": 168971.73,
    "fraud_total": 252662.70999999996,
    "reviews": 600
  },
  {
    "seed": 22,
    "policy": "value",
    "hits": 559,
    "false_alarms": 41,
    "captured": 186751.27000000002,
    "fraud_total": 252662.70999999996,
    "reviews": 600
  },
  {
    "seed": 23,
    "policy": "amount",
    "hits": 490,
    "false_alarms": 110,
    "captured": 205642.05,
    "fraud_total": 281896.58999999997,
    "reviews": 600
  },
  {
    "seed": 23,
    "policy": "score",
    "hits": 562,
    "false_alarms": 38,
    "captured": 204892.98,
    "fraud_total": 281896.58999999997,
    "reviews": 600
  },
  {
    "seed": 23,
    "policy": "value",
    "hits": 558,
    "false_alarms": 42,
    "captured": 215084.86,
    "fraud_total": 281896.58999999997,
    "reviews": 600
  },
  {
    "seed": 24,
    "policy": "amount",
    "hits": 496,
    "false_alarms": 104,
    "captured": 197116.26,
    "fraud_total": 270014.09,
    "reviews": 600
  },
  {
    "seed": 24,
    "policy": "score",
    "hits": 572,
    "false_alarms": 28,
    "captured": 191739.23,
    "fraud_total": 270014.09,
    "reviews": 600
  },
  {
    "seed": 24,
    "policy": "value",
    "hits": 558,
    "false_alarms": 42,
    "captured": 204912.41000000003,
    "fraud_total": 270014.09,
    "reviews": 600
  },
  {
    "seed": 25,
    "policy": "amount",
    "hits": 433,
    "false_alarms": 167,
    "captured": 168384.8,
    "fraud_total": 234291.36,
    "reviews": 600
  },
  {
    "seed": 25,
    "policy": "score",
    "hits": 558,
    "false_alarms": 42,
    "captured": 166323.32,
    "fraud_total": 234291.36,
    "reviews": 600
  },
  {
    "seed": 25,
    "policy": "value",
    "hits": 545,
    "false_alarms": 55,
    "captured": 181192.68,
    "fraud_total": 234291.36,
    "reviews": 600
  },
  {
    "seed": 26,
    "policy": "amount",
    "hits": 481,
    "false_alarms": 119,
    "captured": 197389.88,
    "fraud_total": 265540.65,
    "reviews": 600
  },
  {
    "seed": 26,
    "policy": "score",
    "hits": 559,
    "false_alarms": 41,
    "captured": 195919.84,
    "fraud_total": 265540.65,
    "reviews": 600
  },
  {
    "seed": 26,
    "policy": "value",
    "hits": 544,
    "false_alarms": 56,
    "captured": 203897.19,
    "fraud_total": 265540.65,
    "reviews": 600
  },
  {
    "seed": 27,
    "policy": "amount",
    "hits": 457,
    "false_alarms": 143,
    "captured": 184958.8,
    "fraud_total": 255926.58999999997,
    "reviews": 600
  },
  {
    "seed": 27,
    "policy": "score",
    "hits": 550,
    "false_alarms": 50,
    "captured": 184165.1,
    "fraud_total": 255926.58999999997,
    "reviews": 600
  },
  {
    "seed": 27,
    "policy": "value",
    "hits": 539,
    "false_alarms": 61,
    "captured": 194173.5,
    "fraud_total": 255926.58999999997,
    "reviews": 600
  },
  {
    "seed": 28,
    "policy": "amount",
    "hits": 443,
    "false_alarms": 157,
    "captured": 173783.14,
    "fraud_total": 246393.46,
    "reviews": 600
  },
  {
    "seed": 28,
    "policy": "score",
    "hits": 556,
    "false_alarms": 44,
    "captured": 171842.74,
    "fraud_total": 246393.46,
    "reviews": 600
  },
  {
    "seed": 28,
    "policy": "value",
    "hits": 554,
    "false_alarms": 46,
    "captured": 187189.82,
    "fraud_total": 246393.46,
    "reviews": 600
  },
  {
    "seed": 29,
    "policy": "amount",
    "hits": 480,
    "false_alarms": 120,
    "captured": 193854.77,
    "fraud_total": 269625.13,
    "reviews": 600
  },
  {
    "seed": 29,
    "policy": "score",
    "hits": 536,
    "false_alarms": 64,
    "captured": 175206.92,
    "fraud_total": 269625.13,
    "reviews": 600
  },
  {
    "seed": 29,
    "policy": "value",
    "hits": 560,
    "false_alarms": 40,
    "captured": 204970.94,
    "fraud_total": 269625.13,
    "reviews": 600
  },
  {
    "seed": 30,
    "policy": "amount",
    "hits": 488,
    "false_alarms": 112,
    "captured": 208215.81,
    "fraud_total": 279662.76,
    "reviews": 600
  },
  {
    "seed": 30,
    "policy": "score",
    "hits": 565,
    "false_alarms": 35,
    "captured": 203049.10999999996,
    "fraud_total": 279662.76,
    "reviews": 600
  },
  {
    "seed": 30,
    "policy": "value",
    "hits": 553,
    "false_alarms": 47,
    "captured": 215879.85,
    "fraud_total": 279662.76,
    "reviews": 600
  }
];
