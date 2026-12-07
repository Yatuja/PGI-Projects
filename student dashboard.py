# student_dashboard.py
# Interactive Student Attendance & Performance Dashboard
# Run: python -m streamlit run student_dashboard.py
#
# The dataset is built into this file (see STUDENT_DATA_CSV and
# SUBJECT_DATA_CSV below), so no upload or external file is needed.

from io import StringIO

import pandas as pd
import streamlit as st
import plotly.express as px

SUBJECTS = ["Mathematics", "Programming", "Statistics", "Communication"]
PASS_MARK = 50

# ---------- Built-in dataset ----------
# Exported from student_performance_dashboard.xlsx.
STUDENT_DATA_CSV = """\
Student ID,Department,Year,Attendance Rate (%),Exam Score,Result,Today's Attendance
STU0001,Computer Science,Year 1,82,65,Pass,Attended
STU0002,Computer Science,Year 1,80,72,Pass,Attended
STU0003,Business,Year 1,66,59,Pass,Absent
STU0004,Arts,Year 2,74,74,Pass,Absent
STU0005,Business,Year 4,79,79,Pass,Absent
STU0006,Engineering,Year 1,86,80,Pass,Attended
STU0007,Science,Year 3,88,58,Pass,Attended
STU0008,Arts,Year 1,62,57,Pass,Attended
STU0009,Engineering,Year 2,81,70,Pass,Attended
STU0010,Engineering,Year 1,96,60,Pass,Attended
STU0011,Arts,Year 3,87,87,Pass,Attended
STU0012,Computer Science,Year 2,74,68,Pass,Attended
STU0013,Engineering,Year 2,74,48,Fail,Absent
STU0014,Business,Year 1,86,64,Pass,Attended
STU0015,Science,Year 3,85,91,Pass,Absent
STU0016,Arts,Year 2,81,84,Pass,Attended
STU0017,Engineering,Year 4,91,71,Pass,Attended
STU0018,Business,Year 4,85,78,Pass,Attended
STU0019,Business,Year 4,73,63,Pass,Attended
STU0020,Arts,Year 3,100,78,Pass,Attended
STU0021,Computer Science,Year 3,83,63,Pass,Attended
STU0022,Business,Year 4,100,83,Pass,Attended
STU0023,Science,Year 2,77,72,Pass,Attended
STU0024,Science,Year 2,93,98,Pass,Attended
STU0025,Science,Year 1,72,61,Pass,Attended
STU0026,Engineering,Year 3,83,84,Pass,Attended
STU0027,Computer Science,Year 1,80,50,Pass,Absent
STU0028,Science,Year 2,91,89,Pass,Attended
STU0029,Engineering,Year 4,100,76,Pass,Attended
STU0030,Business,Year 3,69,80,Pass,Attended
STU0031,Science,Year 4,88,84,Pass,Attended
STU0032,Science,Year 2,81,73,Pass,Attended
STU0033,Computer Science,Year 2,85,77,Pass,Attended
STU0034,Science,Year 2,80,88,Pass,Attended
STU0035,Science,Year 4,83,90,Pass,Attended
STU0036,Computer Science,Year 1,76,61,Pass,Attended
STU0037,Computer Science,Year 1,98,90,Pass,Attended
STU0038,Computer Science,Year 2,87,92,Pass,Attended
STU0039,Business,Year 3,60,70,Pass,Attended
STU0040,Science,Year 1,100,98,Pass,Attended
STU0041,Computer Science,Year 2,88,90,Pass,Attended
STU0042,Arts,Year 1,82,75,Pass,Attended
STU0043,Arts,Year 3,58,78,Pass,Absent
STU0044,Science,Year 4,87,86,Pass,Absent
STU0045,Science,Year 1,82,70,Pass,Attended
STU0046,Science,Year 2,94,86,Pass,Attended
STU0047,Computer Science,Year 1,78,64,Pass,Attended
STU0048,Science,Year 2,79,71,Pass,Attended
STU0049,Science,Year 3,89,74,Pass,Attended
STU0050,Business,Year 3,69,80,Pass,Attended
STU0051,Engineering,Year 1,97,83,Pass,Attended
STU0052,Computer Science,Year 1,69,65,Pass,Attended
STU0053,Engineering,Year 1,90,70,Pass,Attended
STU0054,Science,Year 3,57,38,Fail,Absent
STU0055,Computer Science,Year 3,87,74,Pass,Absent
STU0056,Engineering,Year 1,96,67,Pass,Attended
STU0057,Engineering,Year 2,80,65,Pass,Attended
STU0058,Engineering,Year 4,82,100,Pass,Attended
STU0059,Arts,Year 3,92,82,Pass,Attended
STU0060,Engineering,Year 2,81,57,Pass,Attended
STU0061,Computer Science,Year 1,100,95,Pass,Attended
STU0062,Science,Year 1,89,63,Pass,Attended
STU0063,Business,Year 1,74,97,Pass,Absent
STU0064,Computer Science,Year 3,84,85,Pass,Attended
STU0065,Science,Year 4,100,79,Pass,Attended
STU0066,Business,Year 2,100,79,Pass,Attended
STU0067,Computer Science,Year 2,81,62,Pass,Absent
STU0068,Business,Year 3,91,96,Pass,Attended
STU0069,Computer Science,Year 4,85,99,Pass,Attended
STU0070,Engineering,Year 2,85,95,Pass,Attended
STU0071,Engineering,Year 1,91,77,Pass,Attended
STU0072,Arts,Year 3,87,74,Pass,Absent
STU0073,Business,Year 3,96,85,Pass,Attended
STU0074,Engineering,Year 4,72,60,Pass,Attended
STU0075,Science,Year 2,81,94,Pass,Attended
STU0076,Science,Year 2,79,77,Pass,Attended
STU0077,Engineering,Year 3,79,67,Pass,Absent
STU0078,Science,Year 3,77,62,Pass,Attended
STU0079,Science,Year 2,88,95,Pass,Attended
STU0080,Business,Year 3,65,80,Pass,Attended
STU0081,Business,Year 4,85,58,Pass,Attended
STU0082,Arts,Year 4,76,58,Pass,Absent
STU0083,Business,Year 1,79,92,Pass,Attended
STU0084,Computer Science,Year 2,78,64,Pass,Attended
STU0085,Computer Science,Year 1,82,89,Pass,Absent
STU0086,Computer Science,Year 4,69,78,Pass,Attended
STU0087,Arts,Year 4,77,76,Pass,Attended
STU0088,Computer Science,Year 4,86,99,Pass,Attended
STU0089,Arts,Year 1,59,53,Pass,Attended
STU0090,Business,Year 4,66,33,Fail,Attended
STU0091,Arts,Year 4,89,63,Pass,Absent
STU0092,Arts,Year 4,82,84,Pass,Attended
STU0093,Science,Year 4,76,64,Pass,Attended
STU0094,Engineering,Year 2,81,85,Pass,Attended
STU0095,Business,Year 2,84,95,Pass,Attended
STU0096,Computer Science,Year 4,70,78,Pass,Attended
STU0097,Business,Year 4,68,82,Pass,Absent
STU0098,Computer Science,Year 4,56,66,Pass,Attended
STU0099,Arts,Year 4,65,61,Pass,Absent
STU0100,Business,Year 4,84,89,Pass,Attended
STU0101,Engineering,Year 4,79,48,Fail,Absent
STU0102,Science,Year 1,94,71,Pass,Attended
STU0103,Computer Science,Year 4,90,89,Pass,Attended
STU0104,Arts,Year 3,84,87,Pass,Attended
STU0105,Arts,Year 3,82,50,Pass,Attended
STU0106,Computer Science,Year 4,96,83,Pass,Absent
STU0107,Engineering,Year 2,71,51,Pass,Attended
STU0108,Computer Science,Year 2,83,77,Pass,Attended
STU0109,Business,Year 4,75,56,Pass,Attended
STU0110,Engineering,Year 3,89,93,Pass,Attended
STU0111,Computer Science,Year 2,87,75,Pass,Attended
STU0112,Engineering,Year 4,68,80,Pass,Attended
STU0113,Business,Year 1,79,63,Pass,Attended
STU0114,Computer Science,Year 1,75,82,Pass,Attended
STU0115,Science,Year 3,93,81,Pass,Attended
STU0116,Arts,Year 3,68,49,Fail,Absent
STU0117,Arts,Year 2,79,39,Fail,Attended
STU0118,Science,Year 4,62,70,Pass,Attended
STU0119,Engineering,Year 2,84,70,Pass,Absent
STU0120,Business,Year 4,67,59,Pass,Attended
STU0121,Arts,Year 3,85,84,Pass,Attended
STU0122,Engineering,Year 3,94,66,Pass,Attended
STU0123,Computer Science,Year 2,97,92,Pass,Attended
STU0124,Business,Year 4,74,59,Pass,Absent
STU0125,Computer Science,Year 3,85,95,Pass,Attended
STU0126,Science,Year 3,69,71,Pass,Attended
STU0127,Science,Year 3,75,82,Pass,Attended
STU0128,Business,Year 1,80,62,Pass,Attended
STU0129,Business,Year 2,85,90,Pass,Attended
STU0130,Science,Year 3,100,80,Pass,Attended
STU0131,Engineering,Year 2,76,91,Pass,Attended
STU0132,Computer Science,Year 1,66,60,Pass,Attended
STU0133,Arts,Year 1,92,67,Pass,Attended
STU0134,Arts,Year 3,83,79,Pass,Absent
STU0135,Arts,Year 1,87,65,Pass,Attended
STU0136,Computer Science,Year 2,90,92,Pass,Attended
STU0137,Business,Year 1,71,64,Pass,Attended
STU0138,Science,Year 2,84,63,Pass,Absent
STU0139,Engineering,Year 4,77,89,Pass,Attended
STU0140,Computer Science,Year 2,76,64,Pass,Attended
STU0141,Business,Year 2,76,69,Pass,Attended
STU0142,Science,Year 4,80,83,Pass,Attended
STU0143,Arts,Year 1,72,42,Fail,Absent
STU0144,Science,Year 2,70,76,Pass,Attended
STU0145,Engineering,Year 2,88,81,Pass,Attended
STU0146,Science,Year 3,71,75,Pass,Attended
STU0147,Arts,Year 3,69,68,Pass,Attended
STU0148,Computer Science,Year 4,81,56,Pass,Attended
STU0149,Business,Year 1,98,82,Pass,Attended
STU0150,Computer Science,Year 2,66,70,Pass,Absent
STU0151,Business,Year 4,74,59,Pass,Attended
STU0152,Engineering,Year 4,74,87,Pass,Absent
STU0153,Engineering,Year 4,79,63,Pass,Absent
STU0154,Science,Year 1,73,73,Pass,Attended
STU0155,Arts,Year 1,74,57,Pass,Attended
STU0156,Business,Year 3,73,59,Pass,Attended
STU0157,Computer Science,Year 2,81,81,Pass,Attended
STU0158,Arts,Year 1,97,85,Pass,Attended
STU0159,Business,Year 3,69,63,Pass,Attended
STU0160,Computer Science,Year 4,97,75,Pass,Attended
STU0161,Engineering,Year 3,71,77,Pass,Attended
STU0162,Arts,Year 2,64,85,Pass,Attended
STU0163,Business,Year 1,79,96,Pass,Attended
STU0164,Science,Year 3,86,67,Pass,Attended
STU0165,Science,Year 4,90,68,Pass,Attended
STU0166,Engineering,Year 4,73,73,Pass,Attended
STU0167,Business,Year 4,84,98,Pass,Attended
STU0168,Arts,Year 4,70,81,Pass,Absent
STU0169,Business,Year 4,88,76,Pass,Absent
STU0170,Engineering,Year 1,90,68,Pass,Attended
STU0171,Arts,Year 1,80,60,Pass,Attended
STU0172,Business,Year 1,54,67,Pass,Attended
STU0173,Arts,Year 1,95,60,Pass,Attended
STU0174,Arts,Year 3,66,47,Fail,Attended
STU0175,Science,Year 1,76,65,Pass,Attended
STU0176,Engineering,Year 2,82,60,Pass,Attended
STU0177,Computer Science,Year 4,87,86,Pass,Attended
STU0178,Engineering,Year 1,79,85,Pass,Attended
STU0179,Science,Year 4,64,56,Pass,Attended
STU0180,Computer Science,Year 4,76,65,Pass,Absent
STU0181,Business,Year 2,74,73,Pass,Attended
STU0182,Computer Science,Year 4,95,69,Pass,Attended
STU0183,Arts,Year 3,91,78,Pass,Absent
STU0184,Engineering,Year 4,86,69,Pass,Attended
STU0185,Arts,Year 1,83,92,Pass,Attended
STU0186,Engineering,Year 1,98,79,Pass,Attended
STU0187,Science,Year 1,97,70,Pass,Attended
STU0188,Engineering,Year 2,74,63,Pass,Attended
STU0189,Science,Year 3,74,52,Pass,Attended
STU0190,Business,Year 1,95,70,Pass,Attended
STU0191,Arts,Year 1,66,57,Pass,Attended
STU0192,Engineering,Year 3,82,66,Pass,Attended
STU0193,Science,Year 3,58,57,Pass,Absent
STU0194,Engineering,Year 4,91,76,Pass,Attended
STU0195,Computer Science,Year 4,88,76,Pass,Absent
STU0196,Arts,Year 3,91,86,Pass,Attended
STU0197,Computer Science,Year 4,70,84,Pass,Attended
STU0198,Arts,Year 3,88,83,Pass,Attended
STU0199,Science,Year 3,89,73,Pass,Attended
STU0200,Arts,Year 3,79,68,Pass,Attended
STU0201,Computer Science,Year 3,87,77,Pass,Attended
STU0202,Science,Year 2,74,79,Pass,Absent
STU0203,Science,Year 4,67,56,Pass,Absent
STU0204,Computer Science,Year 4,63,45,Fail,Attended
STU0205,Engineering,Year 2,57,73,Pass,Absent
STU0206,Computer Science,Year 3,53,51,Pass,Attended
STU0207,Arts,Year 3,84,81,Pass,Absent
STU0208,Arts,Year 1,74,55,Pass,Attended
STU0209,Computer Science,Year 1,84,66,Pass,Attended
STU0210,Science,Year 2,99,92,Pass,Attended
STU0211,Business,Year 2,79,79,Pass,Absent
STU0212,Computer Science,Year 3,86,71,Pass,Attended
STU0213,Engineering,Year 2,99,99,Pass,Attended
STU0214,Engineering,Year 2,80,72,Pass,Attended
STU0215,Business,Year 4,64,62,Pass,Attended
STU0216,Engineering,Year 1,75,74,Pass,Attended
STU0217,Science,Year 3,55,70,Pass,Attended
STU0218,Arts,Year 4,77,75,Pass,Attended
STU0219,Arts,Year 1,90,71,Pass,Attended
STU0220,Business,Year 3,72,57,Pass,Attended
STU0221,Arts,Year 3,68,73,Pass,Attended
STU0222,Computer Science,Year 2,61,76,Pass,Attended
STU0223,Arts,Year 4,78,75,Pass,Attended
STU0224,Engineering,Year 3,98,76,Pass,Attended
STU0225,Computer Science,Year 1,86,80,Pass,Attended
STU0226,Business,Year 1,70,60,Pass,Attended
STU0227,Computer Science,Year 4,72,85,Pass,Absent
STU0228,Computer Science,Year 3,74,63,Pass,Attended
STU0229,Business,Year 2,78,65,Pass,Attended
STU0230,Science,Year 3,89,85,Pass,Attended
STU0231,Arts,Year 1,70,57,Pass,Attended
STU0232,Computer Science,Year 2,79,95,Pass,Absent
STU0233,Engineering,Year 1,85,82,Pass,Attended
STU0234,Computer Science,Year 2,80,39,Fail,Attended
STU0235,Science,Year 2,73,80,Pass,Attended
STU0236,Engineering,Year 3,84,59,Pass,Attended
STU0237,Computer Science,Year 2,90,93,Pass,Attended
STU0238,Engineering,Year 4,75,58,Pass,Attended
STU0239,Engineering,Year 2,82,68,Pass,Attended
STU0240,Engineering,Year 4,73,68,Pass,Attended
STU0241,Science,Year 1,91,79,Pass,Attended
STU0242,Business,Year 3,81,80,Pass,Attended
STU0243,Arts,Year 2,91,90,Pass,Attended
STU0244,Science,Year 3,100,94,Pass,Attended
STU0245,Computer Science,Year 4,100,71,Pass,Attended
STU0246,Science,Year 4,79,60,Pass,Attended
STU0247,Computer Science,Year 3,95,100,Pass,Attended
STU0248,Engineering,Year 1,77,74,Pass,Attended
STU0249,Arts,Year 1,74,77,Pass,Attended
STU0250,Engineering,Year 2,96,90,Pass,Attended
STU0251,Business,Year 3,66,93,Pass,Attended
STU0252,Business,Year 2,89,84,Pass,Attended
STU0253,Business,Year 1,90,98,Pass,Attended
STU0254,Science,Year 4,72,45,Fail,Attended
STU0255,Science,Year 3,92,65,Pass,Attended
STU0256,Computer Science,Year 4,73,74,Pass,Attended
STU0257,Computer Science,Year 3,73,70,Pass,Attended
STU0258,Computer Science,Year 3,84,71,Pass,Absent
STU0259,Computer Science,Year 4,68,71,Pass,Absent
STU0260,Computer Science,Year 4,94,71,Pass,Attended
STU0261,Science,Year 4,54,61,Pass,Attended
STU0262,Engineering,Year 1,75,71,Pass,Attended
STU0263,Arts,Year 4,67,64,Pass,Attended
STU0264,Engineering,Year 4,74,77,Pass,Attended
STU0265,Engineering,Year 1,75,86,Pass,Attended
STU0266,Engineering,Year 2,75,86,Pass,Attended
STU0267,Engineering,Year 3,99,78,Pass,Attended
STU0268,Science,Year 1,78,84,Pass,Absent
STU0269,Business,Year 1,75,60,Pass,Attended
STU0270,Engineering,Year 3,85,84,Pass,Absent
STU0271,Arts,Year 2,83,82,Pass,Attended
STU0272,Computer Science,Year 1,70,46,Fail,Attended
STU0273,Science,Year 4,86,83,Pass,Attended
STU0274,Science,Year 2,81,70,Pass,Attended
STU0275,Business,Year 4,68,54,Pass,Absent
STU0276,Business,Year 2,75,93,Pass,Attended
STU0277,Business,Year 3,76,56,Pass,Attended
STU0278,Engineering,Year 4,71,69,Pass,Attended
STU0279,Business,Year 2,85,73,Pass,Attended
STU0280,Engineering,Year 1,79,58,Pass,Attended
STU0281,Computer Science,Year 2,79,100,Pass,Attended
STU0282,Arts,Year 1,89,75,Pass,Attended
STU0283,Engineering,Year 1,72,76,Pass,Attended
STU0284,Arts,Year 1,80,76,Pass,Absent
STU0285,Engineering,Year 2,88,85,Pass,Attended
STU0286,Business,Year 4,81,74,Pass,Attended
STU0287,Engineering,Year 2,89,64,Pass,Attended
STU0288,Science,Year 4,89,85,Pass,Attended
STU0289,Computer Science,Year 2,65,77,Pass,Attended
STU0290,Computer Science,Year 4,80,72,Pass,Attended
STU0291,Business,Year 2,82,75,Pass,Attended
STU0292,Science,Year 4,88,95,Pass,Attended
STU0293,Engineering,Year 1,95,76,Pass,Attended
STU0294,Science,Year 1,72,79,Pass,Attended
STU0295,Engineering,Year 3,82,62,Pass,Attended
STU0296,Business,Year 1,84,54,Pass,Attended
STU0297,Computer Science,Year 3,63,58,Pass,Attended
STU0298,Arts,Year 4,68,50,Pass,Attended
STU0299,Arts,Year 1,81,78,Pass,Attended
STU0300,Computer Science,Year 3,94,74,Pass,Absent
STU0301,Science,Year 4,82,96,Pass,Attended
STU0302,Engineering,Year 1,89,69,Pass,Attended
STU0303,Engineering,Year 4,96,67,Pass,Attended
STU0304,Arts,Year 3,95,78,Pass,Attended
STU0305,Science,Year 3,88,57,Pass,Attended
STU0306,Science,Year 2,73,67,Pass,Attended
STU0307,Engineering,Year 3,66,74,Pass,Attended
STU0308,Arts,Year 3,65,73,Pass,Absent
STU0309,Science,Year 4,77,100,Pass,Absent
STU0310,Computer Science,Year 4,69,86,Pass,Attended
STU0311,Computer Science,Year 2,92,63,Pass,Attended
STU0312,Business,Year 1,83,93,Pass,Attended
STU0313,Science,Year 1,69,56,Pass,Absent
STU0314,Engineering,Year 4,83,58,Pass,Attended
STU0315,Arts,Year 3,77,64,Pass,Attended
STU0316,Business,Year 4,58,60,Pass,Attended
STU0317,Engineering,Year 4,85,93,Pass,Attended
STU0318,Arts,Year 2,97,99,Pass,Attended
STU0319,Arts,Year 1,93,48,Fail,Absent
STU0320,Engineering,Year 1,73,67,Pass,Attended
STU0321,Business,Year 2,86,61,Pass,Attended
STU0322,Business,Year 2,83,90,Pass,Attended
STU0323,Science,Year 3,51,67,Pass,Attended
STU0324,Computer Science,Year 1,66,100,Pass,Absent
STU0325,Science,Year 4,84,51,Pass,Attended
STU0326,Engineering,Year 1,66,73,Pass,Attended
STU0327,Science,Year 2,83,68,Pass,Attended
STU0328,Computer Science,Year 1,73,69,Pass,Attended
STU0329,Business,Year 3,95,76,Pass,Attended
STU0330,Computer Science,Year 3,91,100,Pass,Attended
STU0331,Engineering,Year 1,75,71,Pass,Absent
STU0332,Business,Year 2,72,52,Pass,Attended
STU0333,Science,Year 1,83,72,Pass,Attended
STU0334,Science,Year 3,71,51,Pass,Attended
STU0335,Computer Science,Year 4,93,69,Pass,Attended
STU0336,Engineering,Year 4,83,98,Pass,Attended
STU0337,Arts,Year 1,80,66,Pass,Attended
STU0338,Arts,Year 2,79,79,Pass,Absent
STU0339,Engineering,Year 3,88,76,Pass,Attended
STU0340,Science,Year 1,77,85,Pass,Attended
STU0341,Business,Year 2,89,84,Pass,Attended
STU0342,Science,Year 4,82,100,Pass,Attended
STU0343,Engineering,Year 3,84,82,Pass,Absent
STU0344,Arts,Year 4,91,68,Pass,Attended
STU0345,Arts,Year 4,89,76,Pass,Attended
STU0346,Computer Science,Year 3,59,64,Pass,Absent
STU0347,Arts,Year 3,61,59,Pass,Attended
STU0348,Engineering,Year 3,83,62,Pass,Attended
STU0349,Science,Year 2,76,80,Pass,Attended
STU0350,Arts,Year 3,89,62,Pass,Attended
STU0351,Business,Year 1,67,81,Pass,Attended
STU0352,Engineering,Year 2,86,91,Pass,Attended
STU0353,Computer Science,Year 1,88,86,Pass,Attended
STU0354,Arts,Year 2,72,60,Pass,Attended
STU0355,Science,Year 3,100,100,Pass,Attended
STU0356,Engineering,Year 3,69,67,Pass,Attended
STU0357,Science,Year 3,80,74,Pass,Attended
STU0358,Computer Science,Year 4,65,55,Pass,Absent
STU0359,Computer Science,Year 4,80,92,Pass,Absent
STU0360,Science,Year 2,79,56,Pass,Attended
STU0361,Science,Year 4,92,95,Pass,Attended
STU0362,Computer Science,Year 2,91,80,Pass,Attended
STU0363,Business,Year 4,67,67,Pass,Attended
STU0364,Computer Science,Year 2,68,66,Pass,Absent
STU0365,Arts,Year 4,79,80,Pass,Absent
STU0366,Engineering,Year 3,72,46,Fail,Attended
STU0367,Engineering,Year 4,85,85,Pass,Attended
STU0368,Business,Year 3,84,55,Pass,Attended
STU0369,Arts,Year 3,68,70,Pass,Absent
STU0370,Engineering,Year 3,94,94,Pass,Attended
STU0371,Arts,Year 3,100,76,Pass,Attended
STU0372,Engineering,Year 1,75,83,Pass,Attended
STU0373,Arts,Year 2,86,92,Pass,Absent
STU0374,Engineering,Year 2,96,95,Pass,Attended
STU0375,Computer Science,Year 2,80,70,Pass,Attended
STU0376,Arts,Year 1,79,67,Pass,Absent
STU0377,Business,Year 4,69,46,Fail,Attended
STU0378,Business,Year 3,75,88,Pass,Absent
STU0379,Computer Science,Year 2,65,62,Pass,Absent
STU0380,Business,Year 4,87,71,Pass,Absent
STU0381,Arts,Year 4,89,98,Pass,Attended
STU0382,Engineering,Year 1,96,82,Pass,Attended
STU0383,Engineering,Year 3,67,72,Pass,Attended
STU0384,Business,Year 4,79,96,Pass,Attended
STU0385,Arts,Year 3,82,72,Pass,Attended
STU0386,Engineering,Year 2,92,100,Pass,Attended
STU0387,Arts,Year 3,96,91,Pass,Attended
STU0388,Business,Year 4,78,81,Pass,Attended
STU0389,Business,Year 4,83,43,Fail,Attended
STU0390,Science,Year 1,81,86,Pass,Attended
STU0391,Computer Science,Year 4,78,85,Pass,Attended
STU0392,Engineering,Year 1,65,43,Fail,Attended
STU0393,Business,Year 2,94,76,Pass,Attended
STU0394,Science,Year 3,70,77,Pass,Attended
STU0395,Science,Year 2,83,55,Pass,Attended
STU0396,Computer Science,Year 4,72,67,Pass,Absent
STU0397,Computer Science,Year 1,93,55,Pass,Attended
STU0398,Science,Year 2,93,100,Pass,Attended
STU0399,Business,Year 4,93,88,Pass,Attended
STU0400,Arts,Year 2,70,67,Pass,Attended
STU0401,Arts,Year 3,80,61,Pass,Absent
STU0402,Business,Year 1,92,83,Pass,Attended
STU0403,Computer Science,Year 1,94,79,Pass,Attended
STU0404,Business,Year 2,85,40,Fail,Attended
STU0405,Arts,Year 3,93,79,Pass,Attended
STU0406,Arts,Year 4,100,99,Pass,Attended
STU0407,Business,Year 3,100,100,Pass,Attended
STU0408,Business,Year 2,91,60,Pass,Absent
STU0409,Arts,Year 4,62,60,Pass,Attended
STU0410,Engineering,Year 2,78,100,Pass,Attended
STU0411,Computer Science,Year 1,86,64,Pass,Attended
STU0412,Computer Science,Year 2,83,81,Pass,Attended
STU0413,Science,Year 1,82,78,Pass,Attended
STU0414,Science,Year 2,83,52,Pass,Attended
STU0415,Engineering,Year 2,89,58,Pass,Attended
STU0416,Science,Year 3,84,100,Pass,Absent
STU0417,Science,Year 2,74,76,Pass,Attended
STU0418,Science,Year 2,74,61,Pass,Attended
STU0419,Engineering,Year 4,84,64,Pass,Attended
STU0420,Business,Year 3,69,83,Pass,Attended
STU0421,Business,Year 3,86,71,Pass,Attended
STU0422,Computer Science,Year 4,96,78,Pass,Attended
STU0423,Business,Year 3,87,95,Pass,Absent
STU0424,Engineering,Year 1,62,59,Pass,Attended
STU0425,Arts,Year 1,87,71,Pass,Attended
STU0426,Science,Year 2,60,67,Pass,Attended
STU0427,Computer Science,Year 2,100,70,Pass,Attended
STU0428,Arts,Year 2,76,52,Pass,Attended
STU0429,Business,Year 3,84,63,Pass,Attended
STU0430,Engineering,Year 3,81,89,Pass,Attended
STU0431,Computer Science,Year 4,83,63,Pass,Attended
STU0432,Engineering,Year 4,100,90,Pass,Attended
STU0433,Computer Science,Year 3,68,62,Pass,Absent
STU0434,Engineering,Year 2,85,85,Pass,Attended
STU0435,Business,Year 4,57,53,Pass,Attended
STU0436,Arts,Year 4,65,71,Pass,Attended
STU0437,Business,Year 4,91,100,Pass,Absent
STU0438,Computer Science,Year 1,84,71,Pass,Attended
STU0439,Computer Science,Year 1,64,79,Pass,Attended
STU0440,Business,Year 1,84,89,Pass,Attended
STU0441,Science,Year 4,81,72,Pass,Attended
STU0442,Arts,Year 1,100,85,Pass,Attended
STU0443,Engineering,Year 1,65,66,Pass,Attended
STU0444,Business,Year 1,94,72,Pass,Attended
STU0445,Science,Year 3,85,66,Pass,Attended
STU0446,Engineering,Year 4,74,73,Pass,Attended
STU0447,Engineering,Year 1,70,47,Fail,Absent
STU0448,Computer Science,Year 4,72,81,Pass,Attended
STU0449,Computer Science,Year 2,100,95,Pass,Attended
STU0450,Engineering,Year 1,100,65,Pass,Attended
STU0451,Science,Year 4,79,100,Pass,Attended
STU0452,Engineering,Year 1,91,100,Pass,Attended
STU0453,Business,Year 2,82,54,Pass,Attended
STU0454,Computer Science,Year 3,86,84,Pass,Attended
STU0455,Arts,Year 3,69,82,Pass,Absent
STU0456,Computer Science,Year 3,93,84,Pass,Attended
STU0457,Engineering,Year 4,92,77,Pass,Attended
STU0458,Arts,Year 4,84,92,Pass,Attended
STU0459,Business,Year 4,95,90,Pass,Attended
STU0460,Computer Science,Year 1,81,87,Pass,Attended
STU0461,Business,Year 4,80,79,Pass,Attended
STU0462,Engineering,Year 4,76,79,Pass,Attended
STU0463,Business,Year 4,69,73,Pass,Attended
STU0464,Computer Science,Year 1,79,77,Pass,Attended
STU0465,Engineering,Year 4,93,81,Pass,Attended
STU0466,Science,Year 2,76,68,Pass,Attended
STU0467,Business,Year 3,78,87,Pass,Attended
STU0468,Arts,Year 3,71,76,Pass,Attended
STU0469,Engineering,Year 2,80,58,Pass,Attended
STU0470,Arts,Year 1,83,76,Pass,Attended
STU0471,Science,Year 4,85,65,Pass,Attended
STU0472,Science,Year 2,77,89,Pass,Attended
STU0473,Arts,Year 3,87,89,Pass,Attended
STU0474,Arts,Year 2,78,82,Pass,Absent
STU0475,Engineering,Year 1,89,74,Pass,Absent
STU0476,Business,Year 1,94,76,Pass,Attended
STU0477,Arts,Year 3,84,71,Pass,Absent
STU0478,Arts,Year 4,88,86,Pass,Attended
STU0479,Business,Year 4,83,70,Pass,Absent
STU0480,Arts,Year 4,58,57,Pass,Absent
STU0481,Arts,Year 1,85,64,Pass,Absent
STU0482,Science,Year 1,88,83,Pass,Attended
STU0483,Business,Year 1,67,60,Pass,Attended
STU0484,Engineering,Year 4,86,80,Pass,Attended
STU0485,Science,Year 2,72,74,Pass,Absent
STU0486,Science,Year 2,81,76,Pass,Attended
STU0487,Arts,Year 1,100,100,Pass,Attended
STU0488,Engineering,Year 3,75,73,Pass,Attended
STU0489,Arts,Year 1,66,74,Pass,Attended
STU0490,Engineering,Year 1,84,69,Pass,Absent
STU0491,Computer Science,Year 2,98,73,Pass,Attended
STU0492,Science,Year 2,76,83,Pass,Attended
STU0493,Arts,Year 2,88,95,Pass,Attended
STU0494,Science,Year 2,71,73,Pass,Attended
STU0495,Business,Year 2,79,93,Pass,Absent
STU0496,Science,Year 1,86,61,Pass,Attended
STU0497,Business,Year 4,94,93,Pass,Attended
STU0498,Engineering,Year 4,71,58,Pass,Attended
STU0499,Arts,Year 2,89,59,Pass,Attended
STU0500,Science,Year 1,78,62,Pass,Attended
"""

SUBJECT_DATA_CSV = """\
Student ID,Mathematics,Programming,Statistics,Communication,Performance Explanation
STU0001,57,68,70,65,Passed: average is 65.0/100 (at least 50). Strongest in Statistics; Mathematics is the main improvement area.
STU0002,62,76,74,76,Passed: average is 72.0/100 (at least 50). Strongest in Programming; Mathematics is the main improvement area.
STU0003,54,57,62,63,Passed: average is 59.0/100 (at least 50). Strongest in Communication; Mathematics is the main improvement area.
STU0013,34,40,54,64,"Failed: average is 48.0/100 (below 50). Marks below 50 in Mathematics, Programming; targeted subject support and reassessment are recommended."
STU0054,20,29,46,57,"Failed: average is 38.0/100 (below 50). Marks below 50 in Mathematics, Programming, Statistics; targeted subject support and reassessment are recommended."
"""


st.set_page_config(
    page_title="Student Attendance & Performance",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 Student Attendance & Performance Dashboard")
st.caption("Synthetic student dataset | Interactive analytics dashboard")


# ---------- Load built-in data ----------
@st.cache_data
def load_data():
    students = pd.read_csv(StringIO(STUDENT_DATA_CSV))
    subjects = pd.read_csv(StringIO(SUBJECT_DATA_CSV))

    for col in ["Student ID", "Department", "Year", "Today's Attendance"]:
        students[col] = students[col].astype(str).str.strip()
    subjects["Student ID"] = subjects["Student ID"].astype(str).str.strip()

    students["Attendance Rate (%)"] = pd.to_numeric(
        students["Attendance Rate (%)"], errors="coerce"
    )
    students["Average Mark"] = pd.to_numeric(
        students["Exam Score"], errors="coerce"
    )
    students["Result"] = students["Average Mark"].apply(
        lambda x: "Pass" if x >= PASS_MARK else "Fail"
    )

    # Subject marks exist only for the sample students in the workbook's
    # "Student Details" sheet; everyone else has blank subject columns.
    data = students.merge(subjects, on="Student ID", how="left")
    return data.drop(columns=["Exam Score"])


df = load_data()

# ---------- Sidebar filters ----------
with st.sidebar:
    st.header("Filters")
    departments = sorted(df["Department"].dropna().unique().tolist())
    years = sorted(df["Year"].dropna().unique().tolist())

    selected_departments = st.multiselect(
        "Department", departments, default=departments
    )
    selected_years = st.multiselect(
        "Academic year", years, default=years
    )
    selected_results = st.multiselect(
        "Result", ["Pass", "Fail"], default=["Pass", "Fail"]
    )
    selected_attendance = st.multiselect(
        "Today's attendance",
        ["Attended", "Absent"],
        default=["Attended", "Absent"]
    )

filtered = df[
    df["Department"].isin(selected_departments)
    & df["Year"].isin(selected_years)
    & df["Result"].isin(selected_results)
    & df["Today's Attendance"].isin(selected_attendance)
].copy()

if filtered.empty:
    st.warning("No students match the selected filters.")
    st.stop()

# ---------- KPI calculations ----------
total = filtered["Student ID"].nunique()
attendees = filtered.loc[
    filtered["Today's Attendance"] == "Attended", "Student ID"
].nunique()
absentees = filtered.loc[
    filtered["Today's Attendance"] == "Absent", "Student ID"
].nunique()
passed = filtered.loc[filtered["Result"] == "Pass", "Student ID"].nunique()
failed = filtered.loc[filtered["Result"] == "Fail", "Student ID"].nunique()

attendance_rate = attendees / total * 100 if total else 0
pass_rate = passed / total * 100 if total else 0
average_mark = filtered["Average Mark"].mean()

# ---------- KPI cards ----------
st.subheader("Overview")
k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Total students", f"{total:,}")
k2.metric("Attendees", f"{attendees:,}", f"{attendance_rate:.1f}%")
k3.metric("Absentees", f"{absentees:,}")
k4.metric("Passed", f"{passed:,}", f"{pass_rate:.1f}%")
k5.metric("Failed", f"{failed:,}")
k6.metric("Average mark", f"{average_mark:.1f}")

st.divider()

# ---------- Attendance and result charts ----------
left, right = st.columns(2)

with left:
    st.subheader("Attendance distribution")
    attendance_data = pd.DataFrame({
        "Attendance": ["Attended", "Absent"],
        "Students": [attendees, absentees]
    })
    fig_att = px.pie(
        attendance_data,
        names="Attendance",
        values="Students",
        hole=0.58,
        color="Attendance",
        color_discrete_map={"Attended": "#16A34A", "Absent": "#F59E0B"}
    )
    fig_att.update_traces(textposition="inside", textinfo="label+percent")
    fig_att.update_layout(
        margin=dict(t=15, b=15, l=10, r=10), legend_title_text=""
    )
    st.plotly_chart(fig_att)

with right:
    st.subheader("Pass / fail distribution")
    result_data = pd.DataFrame({
        "Result": ["Pass", "Fail"],
        "Students": [passed, failed]
    })
    fig_result = px.pie(
        result_data,
        names="Result",
        values="Students",
        hole=0.58,
        color="Result",
        color_discrete_map={"Pass": "#2563EB", "Fail": "#DC2626"}
    )
    fig_result.update_traces(textposition="inside", textinfo="label+percent")
    fig_result.update_layout(
        margin=dict(t=15, b=15, l=10, r=10), legend_title_text=""
    )
    st.plotly_chart(fig_result)

st.divider()

# ---------- Department performance ----------
st.subheader("Department-wise performance")
dept_summary = (
    filtered.groupby("Department", as_index=False)
    .agg(
        Students=("Student ID", "nunique"),
        Passed=("Result", lambda x: (x == "Pass").sum()),
        Failed=("Result", lambda x: (x == "Fail").sum()),
        Average_Mark=("Average Mark", "mean"),
        Average_Attendance=("Attendance Rate (%)", "mean")
    )
)

c1, c2 = st.columns(2)
with c1:
    dept_long = dept_summary[["Department", "Passed", "Failed"]].melt(
        id_vars="Department",
        value_vars=["Passed", "Failed"],
        var_name="Outcome",
        value_name="Students"
    )
    fig_dept = px.bar(
        dept_long,
        x="Department",
        y="Students",
        color="Outcome",
        barmode="group",
        color_discrete_map={"Passed": "#2563EB", "Failed": "#DC2626"},
        title="Passed vs failed students"
    )
    fig_dept.update_layout(xaxis_title="", yaxis_title="Students")
    st.plotly_chart(fig_dept)

with c2:
    fig_avg = px.bar(
        dept_summary,
        x="Department",
        y="Average_Mark",
        text=dept_summary["Average_Mark"].round(1),
        title="Average marks by department",
        color="Average_Mark",
        color_continuous_scale="Blues"
    )
    fig_avg.add_hline(
        y=PASS_MARK, line_dash="dash", line_color="red",
        annotation_text=f"Pass threshold: {PASS_MARK}"
    )
    fig_avg.update_layout(
        xaxis_title="", yaxis_title="Average mark",
        coloraxis_showscale=False
    )
    st.plotly_chart(fig_avg)

st.divider()

# ---------- Subject performance (sample students only) ----------
st.subheader("Subject-wise performance")
subject_sample = filtered.dropna(subset=SUBJECTS)

if subject_sample.empty:
    st.info(
        "Subject-level marks are only available for a small sample of "
        "students, and none of them match the current filters."
    )
else:
    st.caption(
        f"Based on the {len(subject_sample)} sample student(s) with "
        "subject-level marks that match the current filters."
    )
    subject_means = (
        subject_sample[SUBJECTS]
        .mean()
        .rename_axis("Subject")
        .reset_index(name="Average Mark")
    )
    fig_subject = px.bar(
        subject_means,
        x="Subject",
        y="Average Mark",
        text=subject_means["Average Mark"].round(1),
        color="Average Mark",
        color_continuous_scale="Teal"
    )
    fig_subject.add_hline(
        y=PASS_MARK, line_dash="dash", line_color="red",
        annotation_text=f"Pass threshold: {PASS_MARK}"
    )
    fig_subject.update_layout(
        yaxis_title="Average mark", coloraxis_showscale=False
    )
    st.plotly_chart(fig_subject)

# Attendance vs marks: descriptive relationship, not proof of causation.
fig_scatter = px.scatter(
    filtered,
    x="Attendance Rate (%)",
    y="Average Mark",
    color="Result",
    hover_data=["Student ID", "Department", "Year"],
    color_discrete_map={"Pass": "#2563EB", "Fail": "#DC2626"},
    title="Attendance rate vs average marks"
)
fig_scatter.add_hline(y=PASS_MARK, line_dash="dash", line_color="gray")
st.plotly_chart(fig_scatter)

st.caption(
    "The attendance-versus-marks chart shows association only. "
    "It does not establish that attendance caused a student's result."
)

st.divider()

# ---------- Individual student detail ----------
st.subheader("Individual student performance")

display_cols = [
    "Student ID", "Department", "Year",
    *SUBJECTS,
    "Average Mark", "Result", "Attendance Rate (%)",
    "Today's Attendance", "Performance Explanation"
]

detail = filtered[display_cols].sort_values(
    ["Result", "Average Mark"], ascending=[True, True]
)

st.dataframe(detail, hide_index=True)

csv = detail.to_csv(index=False).encode("utf-8")
st.download_button(
    "Download filtered student records",
    data=csv,
    file_name="filtered_student_performance.csv",
    mime="text/csv"
)

# ---------- Notes ----------
with st.expander("Metric definitions and assumptions"):
    st.markdown("""
    - **Total students:** distinct student IDs after applying filters.
    - **Attendees / absentees:** today's simulated attendance status.
    - **Average mark:** each student's exam score (out of 100). For the
      sample students with subject marks, this equals the mean of
      Mathematics, Programming, Statistics and Communication.
    - **Passed / failed:** average mark is at least 50 / below 50.
    - **Subject-wise chart:** uses only the sample students that have
      subject-level marks; other students show blank subject columns.
    - **Synthetic data:** all student records and marks are generated
      for demonstration, not real institutional reporting.
    - **Reasons:** explanations describe low subject marks and attendance
      patterns. They are not verified causes of academic outcomes.
    """)

