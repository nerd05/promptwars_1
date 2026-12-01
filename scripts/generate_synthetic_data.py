#!/usr/bin/env python3
"""
Synthetic Grievance Dataset Generator
Project: Grievance Root-Cause Intelligence and Repeat-Complaint Prevention (GRIP)
State: Madhya Pradesh, India
Date Range: January 2024 - November 2026
Record Count: 500
Reproducibility: Fixed Seed 42
"""

import os
import sys
import json
import random
import datetime
from pathlib import Path
import pandas as pd
import numpy as np

# Set fixed seed for strict reproducibility
SEED = 42
random.seed(SEED)
np.random.seed(SEED)

OUTPUT_DIR = Path("data/synthetic")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------
# Reference Dictionaries & Taxonomy
# ---------------------------------------------------------

DEPARTMENTS = [
    "Public Health Engineering",
    "Public Works Department",
    "Electricity Department",
    "Municipal Corporation",
    "Social Welfare Department",
    "Food and Civil Supplies",
    "Revenue Department",
    "Public Transport Department",
]

DISTRICTS = {
    "Bhopal": ["MP Nagar", "Arera Colony", "Kolar Road", "Bairagarh", "Karond", "Hoshangabad Road", "TT Nagar", "Shahpura", "Ayodhya Nagar"],
    "Indore": ["Vijay Nagar", "Palasia", "Rajwada", "Bhanwarkuan", "Rau", "Sudama Nagar", "Scheme 54", "Annapurna", "Pardesipura"],
    "Jabalpur": ["Madan Mahal", "Wright Town", "Napier Town", "Adhartal", "Ghamapur", "Gorakhpur", "Ranjhi", "Civil Lines"],
    "Gwalior": ["City Center", "Lashkar", "Morar", "Thatipur", "Hazira", "Maharaj Bada", "Pinto Park", "Deen Dayal Nagar"],
    "Ujjain": ["Freeganj", "Nanakheda", "Mahakal Marg", "Maksi Road", "Rishi Nagar", "Seti Nagar", "Agar Road", "Dewas Gate"],
    "Sagar": ["Makronia", "Civil Lines", "Gopal Ganj", "Cantt Area", "Tili", "Rajghat Road", "Bina Road", "Sanodha"],
    "Rewa": ["Bodbagh", "Civil Lines", "Dhirendra Nagar", "Fort Area", "Saman", "Nehru Nagar", "Kothi Compound", "Ratahara"],
    "Satna": ["Rajendra Nagar", "Bharhut Nagar", "Semariya Chowk", "Maihar Road", "Pateri", "Dhavari", "Mukhtiyar Ganj", "Kripalpur"],
}

ROOT_CAUSES = {
    "RC_01": "Inadequate maintenance",
    "RC_02": "Delayed administrative processing",
    "RC_03": "Infrastructure deterioration",
    "RC_04": "Poor quality inspection",
    "RC_05": "Equipment failure",
    "RC_06": "Resource shortages",
    "RC_07": "Inefficient workflow",
    "RC_08": "Communication failures",
    "RC_09": "Contractor performance issues",
    "RC_10": "Inadequate monitoring",
}

SOURCE_TYPES = [
    "CM Helpline 181",
    "Samadhan Online Portal",
    "District Collectorate Jan-Sunwai",
    "Mobile Citizen App",
    "Written Grievance Petition",
]

STATUS_CHOICES = ["Resolved", "Pending", "In Progress", "Reopened"]
STATUS_WEIGHTS = [0.54, 0.22, 0.14, 0.10]

# ---------------------------------------------------------
# Cluster Scenario Definitions (32 Pre-engineered Clusters)
# ---------------------------------------------------------
# Each cluster represents an underlying systemic civic defect.
# Repeated complaints in a cluster share department, district, locality, root cause, and cluster_id,
# but feature varied wording, varying dates, and distinct citizen viewpoints.

CLUSTER_SCENARIOS = [
    {
        "cluster_id": "CLUST_001",
        "department": "Public Health Engineering",
        "category": "Contaminated Water Supply",
        "district": "Bhopal",
        "locality": "Kolar Road",
        "root_cause_id": "RC_03",
        "root_cause_label": "Infrastructure deterioration",
        "theme": "Corroded ductile iron water pipeline intersecting open drain causing muddy foul water",
        "variants": [
            "Drinking water coming from tap is brownish and smelling like drain water since 4 days in Sector B. Children falling sick.",
            "Tap water in Kolar road near Sarvdharm colony is completely muddy. Sump is full of sludge. Please repair broken line immediately.",
            "Water pipeline broken underground near main market road. Sewage water entering drinking pipe. Very bad smell from morning supply.",
            "We are receiving foul smelling yellow water in taps every morning. Complained last week also but no action. Urgent test needed.",
            "Extremely dirty tap water supply in Sector A and B. People forced to buy private tankers. Fix the old cracked municipal main line.",
            "Contaminated water coming from pipeline since Monday. Several families suffering from stomach infection. Pipeline has rusted.",
            "The drinking water line in Kolar ward 83 is leaking underground right next to sewage nala. Black colored water coming from taps.",
            "Tap water supply totally unfit for consumption. Smells like gutter water. When will PHED replace the damaged old pipe?"
        ]
    },
    {
        "cluster_id": "CLUST_002",
        "department": "Electricity Department",
        "category": "Frequent Outages & Voltage Fluctuations",
        "district": "Indore",
        "locality": "Vijay Nagar",
        "root_cause_id": "RC_05",
        "root_cause_label": "Equipment failure",
        "theme": "Overloaded 11kV distribution transformer blowing internal fuses repeatedly",
        "variants": [
            "Transformer near Scheme 54 square sparks every evening and power trips for 4 to 5 hours. AC and fridge damaged.",
            "Severe low voltage in Vijay Nagar Sector C. Lights flickering constantly. Sub-station operator says transformer oil leaking.",
            "Frequent electricity tripping since 10 days. The distribution transformer is overloaded and catches fire frequently.",
            "Voltage dropping down to 140V every night after 8 PM. Electric motors not running. Replace the faulty colony transformer.",
            "Power outage 6 times in a single day. Lineman replaces fuse wire with thin copper wire and it burns again in two hours.",
            "Repeated breakdown of transformer behind commercial complex. Electricity staff takes 6 hours to respond every time.",
            "Unannounced power cuts every afternoon due to transformer tripping. Students cannot study in this heat.",
            "Burned transformer not replaced despite 3 complaints on 1912 helpline. Current load exceeds rated capacity."
        ]
    },
    {
        "cluster_id": "CLUST_003",
        "department": "Public Works Department",
        "category": "Road Surface & Potholes",
        "district": "Gwalior",
        "locality": "Morar",
        "root_cause_id": "RC_09",
        "root_cause_label": "Contractor performance issues",
        "theme": "Contractor laid substandard thin bituminous layer without bitumen binder, washed away in first rain",
        "variants": [
            "Road constructed just 2 months ago in Morar has developed massive deep craters. Contractor used poor quality tar.",
            "Deep potholes on main Morar market road causing two-wheeler accidents daily. Gravel and stones scattered everywhere.",
            "Substandard road work done by PWD contractor. Entire top tar layer peeled off within one shower. Please hold inquiry.",
            "Big craters right in front of government school. School bus got stuck yesterday. Road contractor disappeared without leveling.",
            "The newly paved patch near Saint Paul school is already broken into potholes. Tar layer thickness was barely half an inch.",
            "Morar to Thatipur connecting link road has turned into dirt track with 1 foot deep ditches. Severe back pain for commuters.",
            "Contractor left repair work incomplete with loose gravel heaps. Bikers skidding daily. Blacklist this agency.",
            "Horrible road condition. PWD engineer passed the bill without inspecting site. Road washed out in first light rain."
        ]
    },
    {
        "cluster_id": "CLUST_004",
        "department": "Municipal Corporation",
        "category": "Solid Waste Collection",
        "district": "Jabalpur",
        "locality": "Adhartal",
        "root_cause_id": "RC_06",
        "root_cause_label": "Resource shortages",
        "theme": "Severe shortage of municipal tipper vehicles and sanitation workers due to unrenewed fleet contract",
        "variants": [
            "Door to door garbage collection vehicle has not visited Adhartal ward 12 since 9 days. Garbage piled outside houses.",
            "Kachra gaadi not arriving regularly. Street corners turned into open dumping grounds. Stray dogs and cows tearing bags.",
            "No municipal cleaner or dustbin van for over a week in Sanjay Nagar area. Foul stench spreading everywhere.",
            "Sanitation vehicle comes only once a week instead of daily. Driver claims half the garbage trucks in depot are broken down.",
            "Waste piling up near primary school gate. Corporation vehicle missing for past ten days. Mosquito menace unbearable.",
            "Garbage collection completely halted in our colony. People throwing waste in open plots. Why is Nagar Nigam not sending vans?",
            "Uncollected domestic waste rotting in front of residential apartments. Driver says depot has no diesel and workers on leave.",
            "No door to door waste pickup in Adhartal since last Tuesday. Cleanliness ranking of city falling due to this negligence."
        ]
    },
    {
        "cluster_id": "CLUST_005",
        "department": "Social Welfare Department",
        "category": "Old Age Pension Disbursement",
        "district": "Rewa",
        "locality": "Bodbagh",
        "root_cause_id": "RC_02",
        "root_cause_label": "Delayed administrative processing",
        "theme": "Backlog at clerk desk in clearing Aadhaar DBT biometric bank seeding files for elderly beneficiaries",
        "variants": [
            "My 72 year old grandmother has not received Indira Gandhi old age pension for last 6 months. Documents verified twice.",
            "Elderly widow pension stopped suddenly since January 2024. Samagra ID and Aadhaar eKYC completed at tehsil but no funds.",
            "Old age pension pending for 5 months. Social welfare clerk keeps saying file is pending signature of Joint Director.",
            "Senior citizen pension not credited in SBI account. Office made us submit physical passbook copy 3 times already.",
            "No pension received for 7 months. My father is bedridden and relies on this monthly 600 rupees for medicines.",
            "Pension portal showing approved status but bank DBT transfer rejected due to administrative delay in updating IFSC code.",
            "Officials in Rewa welfare office refusing to give tracking status of grandmother old age pension arrears. Very frustrating.",
            "Poverty stricken senior citizens made to run from pillar to post for pending social security pension arrears."
        ]
    },
    {
        "cluster_id": "CLUST_006",
        "department": "Food and Civil Supplies",
        "category": "PDS Ration Distribution",
        "district": "Satna",
        "locality": "Semariya Chowk",
        "root_cause_id": "RC_05",
        "root_cause_label": "Equipment failure",
        "theme": "Faulty fingerprint scanner in electronic Point of Sale (e-POS) machine denying ration to laborers",
        "variants": [
            "Ration dealer at shop number 45 refusing wheat and rice because biometric fingerprint machine is not reading elderly thumbs.",
            "e-POS device screen dead at fair price shop. Dealer sent 50 cardholders back without ration for third consecutive day.",
            "Biometric scanner machine failing continuously due to faulty sensor. Daily wage laborers losing work hours standing in line.",
            "Ration shop keeper says machine server is down and scanner hardware is defective. Why no OTP alternative provided?",
            "Electronic scale and POS machine hanging repeatedly. Only 10 people get ration in whole day. Please replace machine.",
            "Could not get monthly quota of wheat as ePOS device refused to recognize my biometric. Machine needs urgent calibration.",
            "Ration dealer turning away BPL card holders saying fingerprint reader hardware stopped functioning since last Friday.",
            "Frequent technical breakdown of ration distribution machine. People waiting in 42 degree sun without water."
        ]
    },
    {
        "cluster_id": "CLUST_007",
        "department": "Revenue Department",
        "category": "Land Mutation (Namantaran)",
        "district": "Ujjain",
        "locality": "Maksi Road",
        "root_cause_id": "RC_07",
        "root_cause_label": "Inefficient workflow",
        "theme": "Redundant manual physical file movement between Patwari, RI and Tehsildar despite digital portal filing",
        "variants": [
            "Applied for agricultural land mutation (Namantaran) 8 months ago. Patwari not sending verification report to Tehsildar.",
            "Online mutation application RCMS/2024/8912 stuck at Reader desk for 120 days. Notice period expired long back.",
            "Inheritance land mutation registry completed in March 2024 but record not updated in B-1 Khasra portal.",
            "Patwari demanding physical file inspection even though all registered sale deed papers uploaded online with digital sign.",
            "Revenue Inspector (RI) not scheduling field demarcation (Seemankan) date. Mutation order stalled for 5 months.",
            "Unnecessary delay in land record transfer after father demise. File lying pending between Patwari circle and Tehsildar room.",
            "Mutation order passed 60 days ago but clerk has not updated digital computerized Khatauni on Bhulekh website.",
            "Repeated visits to Ujjain tehsil office yielded no result. File moved from table to table without any reason."
        ]
    },
    {
        "cluster_id": "CLUST_008",
        "department": "Public Transport Department",
        "category": "City Bus Frequency & Fleet Breakdown",
        "district": "Bhopal",
        "locality": "Hoshangabad Road",
        "root_cause_id": "RC_01",
        "root_cause_label": "Inadequate maintenance",
        "theme": "Poor preventive bus maintenance causing frequent breakdown of BCLL low-floor AC buses on busy corridor",
        "variants": [
            "Route TR-1 city bus frequency is terrible. Waited for 1 hour 15 minutes at Misrod stop. Buses broken down at depot.",
            "BCLL AC bus broke down near Habibganj underpass with smoking radiator. Commuters stranded in peak office hours.",
            "City buses on Hoshangabad road corridor operate with defective air conditioning and screeching brake noise.",
            "Only 2 buses running on entire route instead of 8 scheduled buses. Depot manager says maintenance spares not supplied.",
            "Bhopal city bus broke down midway today morning again. Driver had to ask passengers to alight without refund.",
            "Irregular bus timing. Digital passenger display boards at bus stops are permanently switched off or blank.",
            "Buses are in pathetic condition with torn seats and non-functional pneumatic doors. No regular depot servicing done.",
            "Extreme overcrowding in public buses on route 204 because preceding two scheduled trips were cancelled due to engine trouble."
        ]
    },
    {
        "cluster_id": "CLUST_009",
        "department": "Public Health Engineering",
        "category": "Borewell & Handpump Repair",
        "district": "Sagar",
        "locality": "Makronia",
        "root_cause_id": "RC_06",
        "root_cause_label": "Resource shortages",
        "theme": "Depleted groundwater table and broken pump cylinders with lack of replacement pipes in departmental stores",
        "variants": [
            "Public handpump near community hall is completely dry and handle is loose. No alternative drinking source in 1 km radius.",
            "Government borewell pump burned out 3 weeks ago. PHED mechanic says warehouse has no submersible motor in stock.",
            "Drinking water crisis in Makronia ward 4. Three out of four community handpumps are broken and yielding muddy water.",
            "Handpump chain and washer snapped. Mechanics visited once but said spare pipes are out of stock in Sagar divisional godown.",
            "We have to walk 2 kilometers for water. Handpump repaired last month stopped working again in 4 days.",
            "Deep borewell pump motor tripped permanently. 200 households dependent on this single point for drinking water.",
            "Submersible pump at primary school non functional since reopening. Children bringing water bottles from home.",
            "Handpump handle broken and cylinder jammed. Villagers pooling private money because PHED says no budget for spares."
        ]
    },
    {
        "cluster_id": "CLUST_010",
        "department": "Electricity Department",
        "category": "Faulty Meter & Inflated Billing",
        "district": "Gwalior",
        "locality": "City Center",
        "root_cause_id": "RC_04",
        "root_cause_label": "Poor quality inspection",
        "theme": "Defective batch of smart meters reading 3x actual pulse rate installed without laboratory quality certification",
        "variants": [
            "Received an electricity bill of Rs 18,500 for a 2 room house where normal bill was Rs 1,200. Smart meter running high speed.",
            "The newly installed digital electric meter jumped by 800 units in 10 days even while house was locked. Defective meter batch.",
            "Meter reader never visits and generates average bill with astronomical charges. When questioned, told to pay first and complain later.",
            "New electronic meter reading is defective. Discom testing team did not turn up despite paying 350 Rs meter test fee.",
            "Inflated electricity bill received for month of June. Connected load is 1 kW but billed under commercial tariff.",
            "Smart meter display blinking continuously with error code E-04. High bill issued without taking actual reading.",
            "Excessive billing of 14,000 rupees. Meter shows 50 units consumption in 24 hours with only 2 ceiling fans and lights on.",
            "Discom linemen installed new smart meter without showing zero calibration. Meter running fast even on main switch off."
        ]
    },
    {
        "cluster_id": "CLUST_011",
        "department": "Municipal Corporation",
        "category": "Open Drainage Overflow & Sewage",
        "district": "Indore",
        "locality": "Pardesipura",
        "root_cause_id": "RC_01",
        "root_cause_label": "Inadequate maintenance",
        "theme": "Choked underground storm drainage culvert blocked with accumulated silt and plastic waste prior to monsoon",
        "variants": [
            "Sewage drain overflowing on main road in Pardesipura lane 3. Black gutter water entering inside residential porches.",
            "Manhole cover broken and sewage spilling onto street. Strong foul odor making it impossible to open windows.",
            "Nala cleaning machine never entered our back alley. The drainage line is 100% blocked with silt and construction debris.",
            "Drainage backflow during rain. Dirty water from bathroom floor trap coming up. Corporation sanitation team not responding.",
            "Open drain clogged for over a month. Stagnant filthy water has become breeding ground for dengue mosquitoes.",
            "Gutter water flooded the entire street corner. Pedestrians cannot cross without stepping into sewage.",
            "Municipal sewer jetting suction tanker requested 4 times on helpline. No vehicle dispatched to clear choked pipeline.",
            "Overflowing sewage line right beside vegetable market. Severe health hazard and foul stench everywhere."
        ]
    },
    {
        "cluster_id": "CLUST_012",
        "department": "Public Works Department",
        "category": "Bridge & Culvert Damage",
        "district": "Jabalpur",
        "locality": "Ranjhi",
        "root_cause_id": "RC_03",
        "root_cause_label": "Infrastructure deterioration",
        "theme": "Aged concrete culvert abutment wall fractured from heavy tipper traffic with missing warning signs",
        "variants": [
            "Small bridge culvert near Ranjhi pond has collapsed from side wing. Heavy vehicles crossing dangerously.",
            "Concrete railings on bypass culvert are broken and missing. Risk of fatal accident at night due to lack of streetlights.",
            "Deep void underneath road culvert approach slab. Road can sink any moment under heavy truck load.",
            "Culvert wall developed major structural cracks after recent rains. PWD has not put any barricade or red warning sign.",
            "Damaged bridge pier on link road. Bus drivers avoid the edge because side soil has eroded completely.",
            "Retaining wall of road culvert fell into stream 2 weeks ago. Temporary soil filled by locals already sinking.",
            "Culvert bridge is too narrow and expansion joint is wide open, puncturing car tyres and causing bike falls.",
            "Dangerous gap on edge of culvert. A cyclist fell into ditch yesterday night. Urgent structural repair needed."
        ]
    },
    {
        "cluster_id": "CLUST_013",
        "department": "Social Welfare Department",
        "category": "Disability Aid Equipment",
        "district": "Bhopal",
        "locality": "Shahpura",
        "root_cause_id": "RC_08",
        "root_cause_label": "Communication failures",
        "theme": "Lack of SMS/letter communication on camp dates and eligibility for motorized tricycle distribution",
        "variants": [
            "Applied for motorized tricycle under Divyang welfare scheme 9 months ago. No intimation received about camp dates.",
            "Physically handicapped applicant unable to get motorized tricycle. Office says camp was organized last month without notifying us.",
            "No phone call or SMS update regarding distribution of hearing aid machine despite submission of UDID card and medical board certificate.",
            "Visited Social Welfare directorate 4 times for artificial limb assistance. Staff says beneficiary list is not published.",
            "Disability motorized wheelchair approved on portal in 2024 but no communication on when or where to collect the asset.",
            "Department failed to inform registered Divyang applicants about free aid distribution camp held in district headquarters.",
            "Tracking number for disability scooter application shows no progress since 180 days. Helpline numbers remain unanswered.",
            "Specially abled youth running between civil hospital and welfare office due to conflicting instructions from officials."
        ]
    },
    {
        "cluster_id": "CLUST_014",
        "department": "Food and Civil Supplies",
        "category": "Substandard Grain Quality",
        "district": "Rewa",
        "locality": "Saman",
        "root_cause_id": "RC_10",
        "root_cause_label": "Inadequate monitoring",
        "theme": "Failure of civil supply inspectors to audit damp warehouse grain stock, distributing weevil-infested wheat",
        "variants": [
            "Wheat supplied under NFSA ration card at Saman shop is infested with insects, weevils, and filled with black dirt pebbles.",
            "Rice distributed this month has foul damp storage smell and yellowish color. Totally unfit for human consumption.",
            "PDS shopkeeper forcing poor families to take spoiled, rotten wheat bags or forfeit their monthly ration quota.",
            "Wheat grain received from fair price depot contains almost 20% mud chunks and husk. Ration inspector never inspects stocks.",
            "Rotten smelling grain being distributed under PMGKAY. Children got food poisoning after eating flour made from this wheat.",
            "Flour made from ration shop wheat turns bitter and black. Food inspector not taking samples despite multiple oral protests.",
            "Damaged wheat grains damaged by rain water in warehouse distributed to BPL families. Please audit government godowns.",
            "Shocking quality of PDS wheat. Grains are hollow and full of pest dust. We demand immediate replacement of stock."
        ]
    },
    {
        "cluster_id": "CLUST_015",
        "department": "Revenue Department",
        "category": "Caste & Income Certificate Delays",
        "district": "Satna",
        "locality": "Bharhut Nagar",
        "root_cause_id": "RC_02",
        "root_cause_label": "Delayed administrative processing",
        "theme": "Tehsildar digital signature token expired and not renewed for 3 weeks, holding up Lok Seva Kendra certificates",
        "variants": [
            "Scheduled Caste (SC) certificate application RS/4501 pending for 45 days. College admission deadline is next Monday.",
            "Income certificate required for scholarship not issued by Tehsildar office despite exceeding Public Service Guarantee (PSGA) limit.",
            "Lok Seva Kendra clerk says Tehsildar digital signature certificate (DSC) is expired so digitally signed orders cannot be uploaded.",
            "OBC caste certificate application stuck at Nayab Tehsildar verification level for 35 days without giving any rejection objection.",
            "Urgent income certificate needed for medical reimbursement under Ayushman scheme. Application pending beyond statutory 15 days.",
            "Student career at risk because domicile and caste certificate digital printout not authorized by revenue authority in time.",
            "Tehsildar office asking to re-verify land revenue records from 1950 even when father already holds valid computerized caste certificate.",
            "Administrative paralysis at Satna tehsil. Hundred of students waiting for income certificates before scholarship portal closes."
        ]
    },
    {
        "cluster_id": "CLUST_016",
        "department": "Municipal Corporation",
        "category": "Streetlight Inoperation & Darkness",
        "district": "Ujjain",
        "locality": "Freeganj",
        "root_cause_id": "RC_09",
        "root_cause_label": "Contractor performance issues",
        "theme": "Private streetlight maintenance contractor withholding LED driver replacements due to unpaid municipal billing invoices",
        "variants": [
            "All streetlights in Freeganj lane 4 to 8 are pitch dark for last 3 weeks. Multiple theft attempts reported.",
            "LED street lamps installed on electric poles are not switching on. Contractor says municipality has not cleared his AMC dues.",
            "Entire residential road in pitch darkness every night. Female residents feel unsafe walking home after 8 PM.",
            "Street light timer switch is defective. Lights remain on during bright daylight and shut down at night when needed.",
            "Complained twice on 311 app for non-working street lamps. Ticket marked resolved automatically without replacing burnt LED bulbs.",
            "Ten consecutive street lights defunct between Freeganj bridge and railway colony. Darkness causing frequent road mishaps.",
            "Streetlight contractor removed old bulbs promising new LEDs 20 days ago but has vanished since then.",
            "No street light on inner colony roads. Stray cattle and dogs sitting in dark cause vehicle collisions every night."
        ]
    },
    {
        "cluster_id": "CLUST_017",
        "department": "Public Health Engineering",
        "category": "Overhead Tank Leakage & Valve Glitch",
        "district": "Gwalior",
        "locality": "Hazira",
        "root_cause_id": "RC_05",
        "root_cause_label": "Equipment failure",
        "theme": "Sluice valve jammed half-open at overhead water storage reservoir reducing head pressure in downstream network",
        "variants": [
            "Water pressure in Hazira ward 16 is barely a trickle. Water does not rise above ground level bucket. Sluice valve stuck.",
            "Overhead water tank overflow pipe is leaking thousands of liters of clean water while colony taps remain dry.",
            "Severe low pressure during morning water supply. Electric booster motor unable to pull water from distribution line.",
            "Distribution valve operator opening line for only 15 minutes instead of scheduled 45 minutes due to damaged mechanical valve.",
            "Water supply valve broken at main feeder. Half the colony getting muddy air pressure and zero water.",
            "Residents on first floor haven't received piped water for two weeks. Water tank valve jammed in half shut position.",
            "PHED line operator says main distribution valve is rusty and cannot be turned fully open without breaking.",
            "Huge wastage of drinking water at Hazira overhead tank due to broken float valve while residents suffer dry taps."
        ]
    },
    {
        "cluster_id": "CLUST_018",
        "department": "Electricity Department",
        "category": "Hanging Live Electric Wires",
        "district": "Bhopal",
        "locality": "Bairagarh",
        "root_cause_id": "RC_10",
        "root_cause_label": "Inadequate monitoring",
        "theme": "Sagging 440V overhead distribution lines touching tree branches without safety guard net or line patrol",
        "variants": [
            "Low hanging 11kV live wire sagging just 8 feet above ground in Bairagarh main market. Huge risk of electrocution to trucks and pedestrians.",
            "Electric wire touching tin roof of residential house. Sparks flying whenever wind blows. Discom not pruning tree branches.",
            "Broken electricity service line dangling across the road near bus stand. Lineman tied it with plastic rope to wooden post.",
            "Overhead high tension cables sagging dangerously over school playground. Multiple complaints submitted to junior engineer.",
            "Live phase wire fell on street during light storm. Discom sub-station took 3 hours to trip the feeder line.",
            "Loose aluminum wires dangling near temple entry gate. Children playing nearby. Urgent tensioning of pole wire required.",
            "Electric department has not conducted routine overhead line patrol. Tree branches entangled with high voltage cables.",
            "Discom staff came and put temporary bandage on burnt joint instead of replacing the snapped overhead conductor."
        ]
    },
    {
        "cluster_id": "CLUST_019",
        "department": "Public Transport Department",
        "category": "Metro Feeder & E-Rickshaw Overcharging",
        "district": "Indore",
        "locality": "Rajwada",
        "root_cause_id": "RC_08",
        "root_cause_label": "Communication failures",
        "theme": "Absence of notified rate charts and digital ticket counters at metro feeder hubs causing passenger disputes",
        "variants": [
            "E-rickshaws and feeder vans outside railway station demanding Rs 50 for 1 km journey. No fare rate card displayed by transport dept.",
            "Public transport feeder bus from Rajwada to airport cancelled without any prior passenger notice or app notification.",
            "No fixed fare chart at bus terminus. Auto rickshaw drivers refuse to run by meter and misbehave with elderly commuters.",
            "Smart city transit card recharge portal deducted money from bank account but card balance not updated at metro feeder gate.",
            "Complete lack of route signage boards and schedule information for electric feeder buses in central market area.",
            "Feeder bus drivers charging arbitrary cash fares without issuing electronic ticket receipt. Conductor claims ticket machine battery dead.",
            "Traffic police and transport department have not demarcated official shared-auto stands, creating massive traffic deadlock.",
            "Non-functioning QR code ticketing at Rajwada bus terminal forcing commuters to wait in serpentine ticket lines."
        ]
    },
    {
        "cluster_id": "CLUST_020",
        "department": "Revenue Department",
        "category": "Land Demarcation (Seemankan)",
        "district": "Sagar",
        "locality": "Civil Lines",
        "root_cause_id": "RC_06",
        "root_cause_label": "Resource shortages",
        "theme": "Only one Total Station Machine (TSM) available for entire tehsil, creating 9-month backlog in land demarcation",
        "variants": [
            "Applied for field land boundary demarcation (Seemankan) in January 2024. Revenue Inspector says GPS machine out of order.",
            "Boundary dispute with neighbor escalating. Tehsildar fixed 4 different dates for demarcation but team never arrived at site.",
            "Demarcation fees of Rs 1,500 deposited 7 months ago. Revenue staff claims only one electronic measuring device for whole district.",
            "Patwari and RI postponing land measurement saying modern ETS instrument is busy in VIP survey work.",
            "Encroachment on private registered plot increasing daily while Revenue department delays physical land demarcation.",
            "No surveyor turned up on scheduled Seemankan date. Notices were served to adjacent plot owners but RI remained absent.",
            "Demarcation report not submitted to court even 4 months after field survey was conducted. File locked in tehsil almirah.",
            "Extreme shortage of technical survey equipment in revenue department causing prolonged land disputes and litigation."
        ]
    },
    {
        "cluster_id": "CLUST_021",
        "department": "Municipal Corporation",
        "category": "Stray Cattle & Animal Control",
        "district": "Bhopal",
        "locality": "Karond",
        "root_cause_id": "RC_10",
        "root_cause_label": "Inadequate monitoring",
        "theme": "Lack of monitoring and enforcement on illegal dairy owners letting cattle roam on major traffic intersections",
        "variants": [
            "Dozens of stray cows and bulls sitting in middle of Karond square causing traffic bottlenecks and major bike accidents.",
            "Aggressive stray bull injured a senior citizen on morning walk. Municipal cattle catching vehicle is never seen in our ward.",
            "Illegal dairies in Karond letting their cattle loose on main highway. Nagar Nigam cattle impound team taking bribes and ignoring.",
            "Stray dogs roaming in packs near municipal garbage bin chasing two-wheelers at night. Several rabies bite cases reported.",
            "Traffic blocked for two hours near mandi because stray cows occupying whole road. Corporation has zero control.",
            "Stray cattle feeding on plastic bags and dumping dung all over pedestrian footpaths. Where is the cow shelter fund being used?",
            "Cattle catching squad visited once and caught 2 cows, then released them next day to the same dairy owner without penalty.",
            "Dangerous packs of stray dogs barking and biting delivery boys and school children in Karond housing board colony."
        ]
    },
    {
        "cluster_id": "CLUST_022",
        "department": "Social Welfare Department",
        "category": "Post-Matric Scholarship Delay",
        "district": "Gwalior",
        "locality": "Thatipur",
        "root_cause_id": "RC_07",
        "root_cause_label": "Inefficient workflow",
        "theme": "Repetitive annual institute physical nodal verification required even for continuing degree students",
        "variants": [
            "Post-matric SC/ST scholarship for academic year 2024-25 pending for 10 months. College demanding exam fees or threatening rustication.",
            "Tribal welfare scholarship portal showing 'Pending at District Nodal Officer verification' since December. No reason specified.",
            "OBC scholarship installment not credited. Government college verified student biometric attendance but portal not synced with treasury.",
            "Poor student unable to pay hostel fees because social welfare scholarship grant not released by state treasury department.",
            "Scholarship application rejected citing 'Mismatch in Name' because of single space discrepancy between marksheet and Aadhaar card.",
            "Why must continuing 3rd year engineering students re-submit physical income certificates when policy mandates automatic renewal?",
            "Nodal officer sitting on 400 scholarship sanction files. Students staging protest outside welfare commissioner office.",
            "Delay in scholarship disbursement forcing underprivileged students to take loans at exorbitant interest rates."
        ]
    },
    {
        "cluster_id": "CLUST_023",
        "department": "Public Works Department",
        "category": "Speed Breakers & Road Signage",
        "district": "Indore",
        "locality": "Bhanwarkuan",
        "root_cause_id": "RC_04",
        "root_cause_label": "Poor quality inspection",
        "theme": "Unscientific, unpainted asphalt speed breakers constructed without IRC standard specifications or retro-reflective markers",
        "variants": [
            "Huge unpainted speed breaker constructed near coaching circle on Bhanwarkuan road. Bikers fly in air at night due to zero visibility.",
            "Unscientific asphalt bump erected by local contractor is 10 inches high, hitting car underbody and causing spine injuries.",
            "No white zebra stripes or warning sign boards before newly built speed breaker. Fatal accident occurred two nights ago.",
            "PWD built four consecutive speed bumps within 50 meters outside private hospital without adhering to Indian Road Congress guidelines.",
            "Illegal concrete hump created by local residents. PWD officers inspected last month but did not remove or paint it.",
            "Sharp edged road rumble strips loosening car suspension. Several women on two-wheelers suffered fall due to unpainted hump.",
            "Why are speed breakers not painted with thermoplastic reflective paint? At night during rain it is a death trap.",
            "Lack of quality inspection by PWD junior engineer. The speed hump resembles a small mountain on the road."
        ]
    },
    {
        "cluster_id": "CLUST_024",
        "department": "Public Health Engineering",
        "category": "Water Pipeline Leakage & Burst",
        "district": "Ujjain",
        "locality": "Nanakheda",
        "root_cause_id": "RC_01",
        "root_cause_label": "Inadequate maintenance",
        "theme": "Aged valve joints blown due to water hammer pressure surges during evening pump station startups",
        "variants": [
            "Main drinking water pipeline burst near Nanakheda bus stand fountain. Lakhs of liters of water flooding the road since 3 days.",
            "Underground water pipe leaking heavily. Road has sunk and formed a deep sinkhole. Supply to 500 houses disrupted.",
            "Clean Narmada water flowing down the drain continuously. PHED maintenance gang came, dug hole, and left without repairing pipe.",
            "Severe pipe leakage near government school. Low pressure in surrounding residential lanes as most water escapes on street.",
            "Pipeline ruptured at distribution joint. Mud and dirty silt being sucked into line when water pumps are turned off.",
            "Water gushing out like a fountain from municipal pipe. Roads submerged and commuters unable to navigate the intersection.",
            "PHED repair team tied rubber tube on cracked iron pipe as temporary fix. It blew open again under morning pressure.",
            "Water crisis in colony because primary feeder line burst 48 hours ago. No emergency repair crew deployed."
        ]
    },
    {
        "cluster_id": "CLUST_025",
        "department": "Electricity Department",
        "category": "Street Tree Pruning & Line Faults",
        "district": "Rewa",
        "locality": "Civil Lines",
        "root_cause_id": "RC_01",
        "root_cause_label": "Inadequate maintenance",
        "theme": "Neglected pre-monsoon tree trimming causing high-voltage line phase-to-phase tripping in storm",
        "variants": [
            "Dense eucalyptus tree branches touching 33kV high tension line. Power trips for hours with loud explosions during mild breeze.",
            "Electric department failed to carry out pre-monsoon line maintenance and tree trimming in Civil Lines area.",
            "Power cut since 14 hours. Lineman says tree branch fell on phase conductor near commissioner bungalow.",
            "Tree branches sparking violently against electric wires right outside our bedroom window. Forest and electricity dept passing blame.",
            "Regular seasonal maintenance of feeder lines ignored. Slightest rain leads to blackout across the entire administrative sector.",
            "Sub-station staff claims they have no hydraulic ladder vehicle to prune tall branches interfering with overhead lines.",
            "Hanging phase wires caught in banyan tree branches causing voltage fluctuation that burned my computer motherboard.",
            "Why doesn't the discom conduct scheduled maintenance before monsoon? Every year the same feeder trips repeatedly."
        ]
    },
    {
        "cluster_id": "CLUST_026",
        "department": "Food and Civil Supplies",
        "category": "Ration Card Addition / Deletion (RCMS)",
        "district": "Bhopal",
        "locality": "Arera Colony",
        "root_cause_id": "RC_02",
        "root_cause_label": "Delayed administrative processing",
        "theme": "Backlog of newborn child and newly married daughter-in-law name additions on RCMS portal at DSO office",
        "variants": [
            "Submitted application for adding newborn daughter name to BPL ration card in February 2024. Still pending after 7 months.",
            "Daughter in law name not added to family ration card despite submitting marriage registration certificate and Aadhaar eKYC.",
            "Food supply inspector not verifying family member addition request on RCMS portal. Getting only 15 kg ration instead of 25 kg.",
            "Applied online for separate ration card after family partition. Application marked pending at Food Officer login for 110 days.",
            "Name of deceased grandfather still appearing on ration card while new child name not included despite three visits to DSO counter.",
            "Ration card update portal showing 'Document verification pending at Circle Inspector' for past 4 months without reason.",
            "Systemic delay in processing ration card member additions in Bhopal district. Poor families denied their rightful grain quota.",
            "Clerk asking for physical affidavit when state government has already abolished affidavit requirement under ease of service."
        ]
    },
    {
        "cluster_id": "CLUST_027",
        "department": "Municipal Corporation",
        "category": "Public Park & Playground Maintenance",
        "district": "Gwalior",
        "locality": "Lashkar",
        "root_cause_id": "RC_09",
        "root_cause_label": "Contractor performance issues",
        "theme": "Landscape maintenance contractor abandoned park upkeep after taking advance payment; weeds and broken swings",
        "variants": [
            "Community park in Lashkar ward 32 is completely ruined. Grass has grown 5 feet high and swings are rusted and broken.",
            "Iron see-saw and slide in children park have sharp rusted edges. A 7-year-old child got deep cut on arm yesterday.",
            "Park lights not working and drug addicts occupying benches at night. Municipal contractor not deploying security or gardener.",
            "Boundary wall of public park has collapsed and open debris is dumped inside. Cattle grazing on ornamental plants.",
            "Nagar Nigam awarded garden maintenance contract 6 months ago but contractor never deployed staff or lawn mower.",
            "Walking track inside municipal garden broken into deep cracks. Senior citizens cannot walk without stumbling.",
            "Open gym equipment installed in public park is completely dysfunctional and detached from concrete base. Huge safety hazard.",
            "Total neglect of civic green spaces in Lashkar. Beautiful public park turned into wasteland full of plastic waste and weeds."
        ]
    },
    {
        "cluster_id": "CLUST_028",
        "department": "Public Transport Department",
        "category": "Bus Shelter Maintenance & Passenger Amenities",
        "district": "Satna",
        "locality": "Maihar Road",
        "root_cause_id": "RC_03",
        "root_cause_label": "Infrastructure deterioration",
        "theme": "Tin roof of rural-suburban bus shelters blown away and passenger seating benches dismantled or stolen",
        "variants": [
            "Bus stop shelter on Maihar road has no roof. Passengers forced to stand in scorching sun and heavy rain waiting for buses.",
            "Tin sheets of passenger bus waiting shed were blown away in thunderstorm 5 months ago. Transport dept did not replace roof.",
            "Seating benches at bus stop broken into jagged pieces. Elderly commuters and pregnant women have to stand for hours.",
            "Bus shelter encroached by roadside tea stall and parked motorcycles. Commuters forced to stand on dangerous highway shoulder.",
            "No drinking water or lighting at inter-district bus stop. Complete darkness and anti-social elements gathering after sunset.",
            "Dilapidated bus stop structure leaning dangerously toward road. Structural pillar could collapse during high wind.",
            "Public transport waiting stand in disgraceful state. No timetable, no seats, and garbage accumulated all around.",
            "Passengers travelling toward Maihar temple forced to wait under open sky because PWD/Transport dept failed to rebuild shelter."
        ]
    },
    {
        "cluster_id": "CLUST_029",
        "department": "Revenue Department",
        "category": "Encroachment on Government Land",
        "district": "Indore",
        "locality": "Rau",
        "root_cause_id": "RC_10",
        "root_cause_label": "Inadequate monitoring",
        "theme": "Lack of monitoring by field revenue patwaris enabling commercial encroachment over notified grazing/school land",
        "variants": [
            "Commercial builder constructing boundary wall encroaching 2 acres of government grazing (Charagah) land in Rau circle.",
            "Illegal shops and tin sheds erected on municipal road margin and revenue land. Heavy traffic congestion as road narrowed.",
            "Government school playground being encroached by private land mafia. Complained to Tehsildar but no anti-encroachment drive.",
            "Patwari and local revenue inspector turning blind eye to illegal plotting on notified government revenue survey numbers.",
            "Public passage road blocked by unauthorized construction. Revenue court passed removal order 6 months ago but police force not provided.",
            "Encroachers dumping building debris on public catchment area of pond. Inaction by revenue administration encouraging mafia.",
            "Complaint against unauthorized commercial warehouse built on government nazul land. No demolition notice issued yet.",
            "Why is revenue administration not protecting government land bank? Influential persons grabbing prime plots with impunity."
        ]
    },
    {
        "cluster_id": "CLUST_030",
        "department": "Public Works Department",
        "category": "Bridge Expansion Joint Fault",
        "district": "Bhopal",
        "locality": "TT Nagar",
        "root_cause_id": "RC_05",
        "root_cause_label": "Equipment failure",
        "theme": "Defective neoprene expansion joints in flyover bridge dislodging, creating severe vehicular shock bumps",
        "variants": [
            "Flyover expansion joints on TT Nagar bridge have separated by 4 inches. Heavy thudding sound and vehicle wheel alignment damage.",
            "Rubber seal of flyover expansion joint popped out. Exposed steel angle iron hitting car tyres and causing sudden braking.",
            "Massive bump on flyover joint. Motorcyclists losing balance every morning during rush hour. PWD must replace joint seals.",
            "Dangerous gap on flyover slab. Metal strip has come loose and sticks up like a sharp knife on the lane.",
            "Repeated complaints regarding flyover expansion joint vibrations. Temporary bitumen patch applied by PWD peeled off in 24 hours.",
            "Structural joint on bridge deck making alarming clattering noises when heavy city buses pass overhead.",
            "Car tyres getting damaged on the broken flyover expansion strip. Urgent mechanical replacement of bridge joints required.",
            "Flyover maintenance team ignoring loose bridge metal joints until a major accident takes place."
        ]
    },
    {
        "cluster_id": "CLUST_031",
        "department": "Public Health Engineering",
        "category": "Chlorination & Water Tank Sanitation",
        "district": "Jabalpur",
        "locality": "Wright Town",
        "root_cause_id": "RC_04",
        "root_cause_label": "Poor quality inspection",
        "theme": "Substandard bleaching powder with zero residual chlorine supplied by vendor without chemical quality lab testing",
        "variants": [
            "Water supplied from overhead reservoir has dead insects and algae. Water testing shows zero chlorine presence.",
            "Drinking water smells stale and slimy. Health department issued advisory but PHED water treatment plant not adding bleaching powder.",
            "Outbreak of jaundice in our lane due to unchlorinated municipal water supply. Lab report confirmed presence of coliform bacteria.",
            "Overhead water tank has not been drained and scrubbed for over 18 months. Heavy silt layer at bottom of drinking tank.",
            "Water supplied to Wright Town is yellowish. PHED water chemist is not conducting mandatory daily residual chlorine test.",
            "Bleaching powder used by water treatment plant is expired and counterfeit. No chlorine smell or purification effect in tap water.",
            "Residents suffering from acute gastroenteritis due to contaminated municipal supply. Demand immediate water tank cleaning and chlorination.",
            "Complete failure of quality inspection at municipal water filtration plant. Contaminated water pumped straight to residential pipes."
        ]
    },
    {
        "cluster_id": "CLUST_032",
        "department": "Social Welfare Department",
        "category": "Kalyani (Widow) Pension Documentation",
        "district": "Indore",
        "locality": "Sudama Nagar",
        "root_cause_id": "RC_08",
        "root_cause_label": "Communication failures",
        "theme": "Conflicting guidance on death certificate verification vs Samagra eKYC causing recurring rejection of widow pension files",
        "variants": [
            "Widow pension application of my mother rejected without giving clear reason. Portal says 'Document Incomplete' with no details.",
            "Husband died 8 months ago. Submitted death certificate and Samagra ID 3 times, but welfare counter keeps asking for new affidavits.",
            "Poor widow running between municipal corporation and social welfare office. Each office says the other office has to approve file.",
            "Kalyani pension application submitted under CM Jan Kalyan portal stuck at verification. No SMS alert sent regarding missing documents.",
            "Welfare clerk rejected widow pension claiming age in Aadhaar does not match school certificate. Husband was the sole earner.",
            "No transparent communication from social welfare staff regarding widow pension sanction order status.",
            "Widow pension stopped after one month. Bank says welfare department cancelled sanction; welfare office says bank account issue.",
            "Helpless destitute woman made to run for months for nominal 600 rupees widow pension due to confusing official circulars."
        ]
    }
]

# ---------------------------------------------------------
# Isolated / Unrelated One-Off Complaints
# (To simulate real-world noise & avoid pure clustering)
# ---------------------------------------------------------
ONE_OFF_TEMPLATES = [
    {
        "department": "Public Works Department",
        "category": "Footpath Construction",
        "text": "Pedestrian footpath tiles on link road broken by telecom optical fiber cable trenching. Walkway rendered unusable.",
        "root_cause_id": "RC_09",
        "root_cause_label": "Contractor performance issues"
    },
    {
        "department": "Electricity Department",
        "category": "Tree Branch Fire",
        "text": "Dry eucalyptus tree branch fell on 220V street line and caught fire near transformer. Prompt power shutoff required.",
        "root_cause_id": "RC_01",
        "root_cause_label": "Inadequate maintenance"
    },
    {
        "department": "Municipal Corporation",
        "category": "Encroachment on Footpath",
        "text": "Temporary vendor placed vegetable stall on footbridge stairs, blocking commuter movement during train arrival times.",
        "root_cause_id": "RC_10",
        "root_cause_label": "Inadequate monitoring"
    },
    {
        "department": "Social Welfare Department",
        "category": "Braille Material Availability",
        "text": "Government braille press books for visually impaired class 10 students not delivered to district library this academic session.",
        "root_cause_id": "RC_06",
        "root_cause_label": "Resource shortages"
    },
    {
        "department": "Food and Civil Supplies",
        "category": "Kerosene Quota Discrepancy",
        "text": "Ration shop dealer diverted subsidised blue kerosene quota meant for non-electrified tribal hamlets to commercial operators.",
        "root_cause_id": "RC_10",
        "root_cause_label": "Inadequate monitoring"
    },
    {
        "department": "Revenue Department",
        "category": "Land Record Typo",
        "text": "Typographical error in father name spelling on computerized Khasra record number 45/2. Correction application pending for 90 days.",
        "root_cause_id": "RC_02",
        "root_cause_label": "Delayed administrative processing"
    },
    {
        "department": "Public Transport Department",
        "category": "Bus Conductor Behavior",
        "text": "City bus conductor on route 11 refused to accept Rs 10 coin and used abusive language with student commuter.",
        "root_cause_id": "RC_08",
        "root_cause_label": "Communication failures"
    },
    {
        "department": "Public Health Engineering",
        "category": "Water Meter Calibration",
        "text": "Commercial bulk water meter installed at dairy cooperative running at double speed. Request independent laboratory calibration.",
        "root_cause_id": "RC_04",
        "root_cause_label": "Poor quality inspection"
    },
    {
        "department": "Municipal Corporation",
        "category": "Public Urinal Sanitization",
        "text": "Public urinal near bus terminal in filthy state with broken flush pipe and no running water. Severe odor in surrounding market.",
        "root_cause_id": "RC_01",
        "root_cause_label": "Inadequate maintenance"
    },
    {
        "department": "Electricity Department",
        "category": "New Connection Delay",
        "text": "Applied for domestic single-phase electricity connection 60 days ago. Demand note paid online but meter not installed by lineman.",
        "root_cause_id": "RC_07",
        "root_cause_label": "Inefficient workflow"
    },
    {
        "department": "Public Works Department",
        "category": "Road Side Drain Cover",
        "text": "Heavy cast iron manhole frame installed 3 inches above road surface level, causing dangerous jerks to passing vehicles.",
        "root_cause_id": "RC_04",
        "root_cause_label": "Poor quality inspection"
    },
    {
        "department": "Social Welfare Department",
        "category": "Hostel Mess Hygiene",
        "text": "Post-matric boys welfare hostel mess food quality is substandard. Dal is watery and rice contains small stone particles.",
        "root_cause_id": "RC_10",
        "root_cause_label": "Inadequate monitoring"
    },
    {
        "department": "Food and Civil Supplies",
        "category": "Fair Price Shop Opening Hours",
        "text": "Ration dealer opens shop only 2 days in a month at irregular hours, causing long queues and missed rations for laborers.",
        "root_cause_id": "RC_10",
        "root_cause_label": "Inadequate monitoring"
    },
    {
        "department": "Revenue Department",
        "category": "Crop Loss Compensation (RBC 6-4)",
        "text": "Hailstorm crop damage survey conducted in March 2024 but compensation amount under RBC 6-4 not credited to bank account.",
        "root_cause_id": "RC_02",
        "root_cause_label": "Delayed administrative processing"
    },
    {
        "department": "Public Transport Department",
        "category": "Night Bus Service",
        "text": "No city bus available connecting railway junction to outer residential suburbs after 9:30 PM, leaving commuters to overcharging autos.",
        "root_cause_id": "RC_06",
        "root_cause_label": "Resource shortages"
    },
    {
        "department": "Public Health Engineering",
        "category": "Filter Plant Turbidity",
        "text": "Water supplied after sudden heavy rainfall contains high suspended clay particles due to inadequate coagulant dosing at filter plant.",
        "root_cause_id": "RC_05",
        "root_cause_label": "Equipment failure"
    }
]

# Resolution remarks pool
RESOLVED_REMARKS = [
    "Field inspection completed by junior engineer. Defective component replaced and service restored to normal parameters.",
    "Contractor directed to rectify the defect under defect liability period (DLP). Physical site inspection verified.",
    "File verified and approved by competent authority. Digital record updated on state portal.",
    "Technical maintenance team deployed with spare parts. Necessary overhaul completed successfully.",
    "Sanitation vehicle rerouted and accumulated garbage cleared from location. Regular monitoring instituted.",
    "Biometric system recalibrated and software patch installed. Beneficiary verification completed.",
    "Overhead line retensioned and damaged insulator replaced. Feeder operational without faults.",
    "New sluice valve fitted and pipeline pressure tested. Normal flow established.",
    "Site inspected jointly with complainant. Action taken to satisfaction of local residents.",
    "Intervention completed as per departmental standard operating procedures. Case closed with photographic proof."
]

IN_PROGRESS_REMARKS = [
    "Work order issued to maintenance agency. Execution scheduled to commence within 48 hours.",
    "Field report received from revenue inspector. Matter placed before competent authority for sanction.",
    "Procurement request initiated for replacement hardware. Delivery expected shortly.",
    "Joint site inspection scheduled for tomorrow with technical team and complainant.",
    "Temporary restoration completed. Permanent overhaul work currently under progress at site."
]

REOPENED_REMARKS = [
    "Complainant reported recurrence of the exact same problem 4 days after closure. Reopened for field re-inspection.",
    "Previous repair failed under pressure. Nodal officer directed executive engineer to re-investigate on priority.",
    "Citizen dissatisfied with closure as physical defect remains unrectified. Re-assigned to divisional in-charge.",
    "Quality inspection revealed substandard temporary patch. Work rejected and vendor instructed to re-do completely."
]

def generate_random_date(start_date: datetime.date, end_date: datetime.date) -> datetime.date:
    """Generate a random date between start_date and end_date."""
    delta_days = (end_date - start_date).days
    random_days = random.randint(0, delta_days)
    return start_date + datetime.timedelta(days=random_days)

def introduce_realism_noise(text: str) -> str:
    """Occasionally introduce minor typos, realistic variations or capitalization."""
    r = random.random()
    if r < 0.08:
        # Minor typo or colloquialism
        typo_map = {
            "water": "watr",
            "complaint": "complian",
            "transformer": "transfomer",
            "urgently": "urgentely",
            "pothole": "pot hole",
            "pipeline": "pipe line",
            "please": "plz",
            "maintenance": "maintainance",
            "received": "recieved",
            "officer": "officier"
        }
        for word, typo in typo_map.items():
            if word in text:
                text = text.replace(word, typo, 1)
                break
    elif r < 0.15:
        # Prepend formal or distressed Indian citizen salutations
        salutations = [
            "Respected Sir, ",
            "To the Collector sir, ",
            "Sir, ",
            "Kindly look into this urgent issue: ",
            "Urgent request: ",
            "Dear Authorities, ",
        ]
        text = random.choice(salutations) + text
    return text

def make_cluster_followup_variant(cluster: dict, variant_idx: int, seen_texts: set) -> str:
    """Create a distinct, non-duplicated complaint text for cluster entries beyond base variants."""
    base = cluster["variants"][variant_idx % len(cluster["variants"])]
    category = cluster["category"]
    locality = cluster["locality"]
    district = cluster["district"]

    extra_styles = [
        lambda: f"{category} issue unresolved in {locality}. {base}",
        lambda: f"Residents of {locality}, {district} facing recurring {category.lower()}. {base} Please intervene immediately.",
        lambda: f"Short update from {locality}: {category.lower()} problem persists this week as well.",
        lambda: f"Multiple households near {locality} sector {variant_idx - 5} affected by {category.lower()}. Earlier complaint was closed without actual field work; problem continues.",
        lambda: f"Urgent attention needed in {locality} ({district}): {base} This has been going on repeatedly for weeks and local staff has taken no lasting action.",
    ]
    style_fn = extra_styles[(variant_idx - len(cluster["variants"])) % len(extra_styles)]
    candidate = introduce_realism_noise(style_fn())
    attempt = 0
    while candidate in seen_texts:
        attempt += 1
        candidate = introduce_realism_noise(f"[Ward ref {variant_idx + attempt}] {style_fn()}")
    seen_texts.add(candidate)
    return candidate


def make_unique_one_off_text(template: dict, district: str, locality: str, idx: int, seen_texts: set) -> str:
    """Create a unique isolated complaint description with varied length (short to detailed)."""
    base = template["text"]
    cat = template["category"].lower()
    lanes = ["Lane 1", "Sector B", "Main Bazaar", "Station Road", "Colony Phase 2", "Cross Road 4", "Block C", "Market Chowk"]
    durations = ["since 5 days", "for the past 2 weeks", "over the last month", "since Monday", "for 3 weeks now", "since last fortnight"]
    lane = lanes[idx % len(lanes)]
    dur = durations[(idx * 3) % len(durations)]

    style_idx = idx % 5
    if style_idx == 0:
        # Short terse complaint (8-14 words)
        text = f"{template['category']} problem at {lane}, {locality} ({district}) {dur}."
    elif style_idx == 1:
        # Direct location-enriched variant
        text = f"In {locality} ({lane}), {base}"
    elif style_idx == 2:
        # Detailed multi-sentence complaint
        text = (
            f"Citizen grievance from {lane}, {locality} in {district} district regarding {cat}. "
            f"{base} The situation has been continuing {dur} and residents request prompt inspection by {template['department']}."
        )
    elif style_idx == 3:
        # Conversational / informal variant
        text = f"{base} Location is near {lane}, {locality} ({district}). Facing difficulty {dur}, kindly resolve."
    else:
        # Formal petition-style variant
        text = (
            f"This is to bring to the notice of {template['department']} ({district}) that at {lane}, {locality}, "
            f"there is an issue of {cat} {dur}. {base}"
        )

    candidate = introduce_realism_noise(text)
    attempt = 0
    while candidate in seen_texts:
        attempt += 1
        candidate = introduce_realism_noise(f"{text} (Ref #{idx}-{attempt})")
    seen_texts.add(candidate)
    return candidate


def build_dataset():
    records = []
    seen_texts = set()
    start_date = datetime.date(2024, 1, 1)
    end_date = datetime.date(2026, 11, 25)

    # 1. Generate cluster complaints (368 records across 32 clusters)
    # This guarantees robust cluster formation and ~38-40% repeat complaints.
    cluster_records = []

    for c_idx, cluster in enumerate(CLUSTER_SCENARIOS):
        # Determine number of complaints in this cluster: 11 or 12 complaints
        n_complaints = 12 if c_idx < 16 else 11

        # Base submission date for cluster emergence
        cluster_base_date = generate_random_date(start_date, end_date - datetime.timedelta(days=120))
        cumulative_days = 0

        for i in range(n_complaints):
            # Select variant template or generate distinct non-duplicated follow-up text
            if i < len(cluster["variants"]):
                raw_text = cluster["variants"][i]
                complaint_text = introduce_realism_noise(raw_text)
                if complaint_text in seen_texts:
                    complaint_text = f"{complaint_text} ({cluster['locality']}, {cluster['district']})"
                seen_texts.add(complaint_text)
            else:
                complaint_text = make_cluster_followup_variant(cluster, i, seen_texts)

            # Submission date strictly non-decreasing within cluster so repeats follow initial complaints
            if i > 0:
                cumulative_days += random.randint(2, 8)
            sub_date = cluster_base_date + datetime.timedelta(days=cumulative_days)
            if sub_date > end_date:
                sub_date = end_date

            # Early complaints in each cluster represent initial distinct reports;
            # subsequent 6 complaints represent repeat grievances concerning the already-reported failure.
            is_repeat = (i >= (n_complaints - 6))
            
            # Status distribution
            status = random.choices(STATUS_CHOICES, weights=STATUS_WEIGHTS)[0]
            
            # Resolution date and remarks
            res_date = None
            res_remarks = None
            
            if status == "Resolved":
                duration = random.randint(2, 35)
                res_date = sub_date + datetime.timedelta(days=duration)
                if res_date > end_date:
                    res_date = end_date
                res_remarks = random.choice(RESOLVED_REMARKS)
            elif status == "Reopened":
                duration = random.randint(3, 20)
                res_date = sub_date + datetime.timedelta(days=duration)
                if res_date > end_date:
                    res_date = end_date
                res_remarks = random.choice(REOPENED_REMARKS)
            elif status == "In Progress":
                # Optional preliminary remarks
                if random.random() < 0.70:
                    res_remarks = random.choice(IN_PROGRESS_REMARKS)
            elif status == "Pending":
                res_date = None
                res_remarks = None # Missing optional value as required
            
            # Source type
            source = random.choice(SOURCE_TYPES)
            if random.random() < 0.02:
                source = None # Occasional missing optional value

            # Locality optional missing value (rarely, citizen omitted locality)
            locality = cluster["locality"]
            if random.random() < 0.015:
                locality = None

            cluster_records.append({
                "complaint_text": complaint_text,
                "department": cluster["department"],
                "category": cluster["category"],
                "district": cluster["district"],
                "locality": locality,
                "submission_date": sub_date.isoformat(),
                "resolution_date": res_date.isoformat() if res_date else None,
                "status": status,
                "resolution_remarks": res_remarks,
                "is_repeat_complaint": is_repeat,
                "root_cause_id": cluster["root_cause_id"],
                "root_cause_label": cluster["root_cause_label"],
                "cluster_id": cluster["cluster_id"],
                "source_type": source,
            })

    # 2. Generate isolated / one-off complaints (to reach exactly 500 records)
    records.extend(cluster_records)
    needed_one_offs = 500 - len(records)

    for k in range(needed_one_offs):
        template = ONE_OFF_TEMPLATES[k % len(ONE_OFF_TEMPLATES)]

        # Pick random district and locality
        dist = random.choice(list(DISTRICTS.keys()))
        loc = random.choice(DISTRICTS[dist])

        sub_date = generate_random_date(start_date, end_date)
        status = random.choices(STATUS_CHOICES, weights=[0.60, 0.20, 0.15, 0.05])[0]

        res_date = None
        res_remarks = None
        if status == "Resolved":
            duration = random.randint(1, 28)
            res_date = sub_date + datetime.timedelta(days=duration)
            if res_date > end_date:
                res_date = end_date
            res_remarks = random.choice(RESOLVED_REMARKS)
        elif status == "Reopened":
            duration = random.randint(3, 15)
            res_date = sub_date + datetime.timedelta(days=duration)
            if res_date > end_date:
                res_date = end_date
            res_remarks = random.choice(REOPENED_REMARKS)
        elif status == "In Progress":
            if random.random() < 0.50:
                res_remarks = random.choice(IN_PROGRESS_REMARKS)

        source = random.choice(SOURCE_TYPES)
        if random.random() < 0.02:
            source = None

        text = make_unique_one_off_text(template, dist, loc, k, seen_texts)
        
        records.append({
            "complaint_text": text,
            "department": template["department"],
            "category": template["category"],
            "district": dist,
            "locality": loc,
            "submission_date": sub_date.isoformat(),
            "resolution_date": res_date.isoformat() if res_date else None,
            "status": status,
            "resolution_remarks": res_remarks,
            "is_repeat_complaint": False, # One-offs are distinct non-repeats
            "root_cause_id": template["root_cause_id"],
            "root_cause_label": template["root_cause_label"],
            "cluster_id": f"CLUST_ISOLATED_{k+1:03d}",
            "source_type": source,
        })

    # Shuffle records with fixed seed to interleave clusters naturally
    random.shuffle(records)

    # Assign strictly unique, clean grievance IDs
    for idx, rec in enumerate(records, start=1):
        year = rec["submission_date"][:4]
        rec["grievance_id"] = f"MP-GRV-{year}-{idx:04d}"

    # Verify count
    assert len(records) == 500, f"Expected 500 records, got {len(records)}"

    df_full = pd.DataFrame(records)

    # Enforce precise column ordering as requested
    full_cols = [
        "grievance_id",
        "complaint_text",
        "department",
        "category",
        "district",
        "locality",
        "submission_date",
        "resolution_date",
        "status",
        "resolution_remarks",
        "is_repeat_complaint",
        "root_cause_id",
        "root_cause_label",
        "cluster_id",
        "source_type"
    ]
    df_full = df_full[full_cols]

    # Model input dataset (strictly hiding root_cause_id, root_cause_label, cluster_id)
    model_input_cols = [
        "grievance_id",
        "complaint_text",
        "department",
        "category",
        "district",
        "locality",
        "submission_date",
        "resolution_date",
        "status",
        "resolution_remarks",
        "is_repeat_complaint",
        "source_type"
    ]
    df_model_input = df_full[model_input_cols]

    # Ground truth dataset (strictly for evaluation)
    ground_truth_cols = [
        "grievance_id",
        "root_cause_id",
        "root_cause_label",
        "cluster_id",
        "is_repeat_complaint"
    ]
    df_ground_truth = df_full[ground_truth_cols]

    # Write files
    model_input_path = OUTPUT_DIR / "model_input.csv"
    ground_truth_path = OUTPUT_DIR / "ground_truth.csv"
    complete_excel_path = OUTPUT_DIR / "complete_dataset.xlsx"

    df_model_input.to_csv(model_input_path, index=False, encoding="utf-8")
    df_ground_truth.to_csv(ground_truth_path, index=False, encoding="utf-8")

    disclaimer_df = pd.DataFrame([
        {"field": "dataset_name", "value": "Synthetic Government Grievance Dataset (Madhya Pradesh)"},
        {"field": "is_synthetic", "value": True},
        {"field": "synthetic_disclaimer", "value": "ALL RECORDS ARE ARTIFICIALLY GENERATED FOR RESEARCH AND SYSTEM BENCHMARKING. THEY DO NOT REPRESENT ACTUAL GOVERNMENT COMPLAINTS OR LIVING INDIVIDUALS."},
        {"field": "random_seed", "value": SEED},
        {"field": "total_records", "value": len(df_full)},
        {"field": "date_range", "value": f"{df_full['submission_date'].min()} to {df_full['submission_date'].max()}"},
    ])
    with pd.ExcelWriter(complete_excel_path, engine="openpyxl") as writer:
        df_full.to_excel(writer, index=False, sheet_name="Synthetic_Grievances")
        disclaimer_df.to_excel(writer, index=False, sheet_name="Metadata_Disclaimer")

    # Compute exact metrics for metadata and quality report
    repeat_count = int(df_full["is_repeat_complaint"].sum())
    repeat_pct = round((repeat_count / len(df_full)) * 100, 2)
    word_counts = df_full["complaint_text"].str.split().str.len()
    exact_duplicates = int(df_full["complaint_text"].duplicated().sum())

    res_mask = df_full["resolution_date"].notnull()
    res_df = df_full[res_mask].copy()
    res_df["dur_days"] = (pd.to_datetime(res_df["resolution_date"]) - pd.to_datetime(res_df["submission_date"])).dt.days
    avg_dur_by_status = {k: round(float(v), 2) for k, v in res_df.groupby("status")["dur_days"].mean().items()}

    dept_counts = {k: int(v) for k, v in df_full["department"].value_counts().items()}
    dist_counts = {k: int(v) for k, v in df_full["district"].value_counts().items()}
    rc_counts_df = df_full.groupby(["root_cause_id", "root_cause_label"]).size().reset_index(name="count").sort_values("count", ascending=False)
    status_counts = {k: int(v) for k, v in df_full["status"].value_counts().items()}
    missing_vals = {k: int(v) for k, v in df_full.isnull().sum().items()}

    metadata = {
        "dataset_name": "Synthetic Government Grievance Dataset (Madhya Pradesh)",
        "is_synthetic": True,
        "synthetic_disclaimer": "ALL RECORDS ARE ARTIFICIALLY GENERATED FOR RESEARCH AND SYSTEM BENCHMARKING. THEY DO NOT REPRESENT ACTUAL GOVERNMENT COMPLAINTS OR LIVING INDIVIDUALS.",
        "project": "Grievance Root-Cause Intelligence and Repeat-Complaint Prevention (GRIP)",
        "generation_timestamp": datetime.datetime.now().isoformat(),
        "random_seed": SEED,
        "total_records": len(df_full),
        "state": "Madhya Pradesh",
        "country": "India",
        "language": "English",
        "date_range": {
            "start": str(df_full["submission_date"].min()),
            "end": str(df_full["submission_date"].max())
        },
        "repeat_complaints": {
            "count": repeat_count,
            "percentage": repeat_pct,
            "target_range": "35% - 45%"
        },
        "departments_count": len(DEPARTMENTS),
        "districts_count": len(DISTRICTS),
        "root_causes_count": len(ROOT_CAUSES),
        "clusters_count": int(df_full["cluster_id"].nunique()),
        "exact_duplicate_texts": exact_duplicates,
        "word_count_stats": {
            "min": int(word_counts.min()),
            "mean": round(float(word_counts.mean()), 2),
            "max": int(word_counts.max())
        },
        "department_distribution": dept_counts,
        "district_distribution": dist_counts,
        "root_cause_distribution": {row["root_cause_label"]: int(row["count"]) for _, row in rc_counts_df.iterrows()},
        "status_distribution": status_counts,
        "avg_resolution_days_by_status": avg_dur_by_status,
        "missing_values": missing_vals,
        "files_generated": [
            "data/synthetic/model_input.csv",
            "data/synthetic/ground_truth.csv",
            "data/synthetic/complete_dataset.xlsx",
            "data/synthetic/data_dictionary.md",
            "data/synthetic/generation_metadata.json",
            "data/synthetic/dataset_quality_report.md"
        ]
    }

    metadata_path = OUTPUT_DIR / "generation_metadata.json"
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    # Generate synchronized dataset_quality_report.md from exact computed metrics
    dept_rows = "\n".join(f"| {d} | {c} | {c / len(df_full) * 100:.1f}% |" for d, c in dept_counts.items())
    dist_rows = "\n".join(
        f"| {d} | {c} | {c / len(df_full) * 100:.1f}% | {', '.join(DISTRICTS[d][:5])} |"
        for d, c in dist_counts.items()
    )
    rc_rows = "\n".join(
        f"| `{row['root_cause_id']}` | {row['root_cause_label']} | {int(row['count'])} | {int(row['count']) / len(df_full) * 100:.1f}% |"
        for _, row in rc_counts_df.iterrows()
    )
    status_rows = "\n".join(
        f"| **{s}** | {c} | {c / len(df_full) * 100:.1f}% | {f'{avg_dur_by_status[s]} days' if s in avg_dur_by_status else 'N/A (unresolved)'} |"
        for s, c in status_counts.items()
    )
    mandatory_set = {"grievance_id", "complaint_text", "department", "category", "district", "submission_date", "status", "is_repeat_complaint", "root_cause_id", "root_cause_label", "cluster_id"}
    missing_rows = "\n".join(
        f"| `{col}` | {'Mandatory' if col in mandatory_set else 'Optional'} | {cnt} | {cnt / len(df_full) * 100:.1f}% |"
        for col, cnt in missing_vals.items()
    )

    quality_report = f"""# Synthetic Dataset Quality & Validation Report
## Grievance Root-Cause Intelligence and Repeat-Complaint Prevention (GRIP)

**Random Seed:** {SEED} (Strictly Reproducible)  
**Total Records:** {len(df_full)}  
**State:** Madhya Pradesh, India  
**Observed Submission Date Range:** {df_full['submission_date'].min()} to {df_full['submission_date'].max()}  

> **SYNTHETIC DATA DISCLAIMER**  
> All records in this dataset are artificially generated for research and algorithmic benchmarking. They do not represent actual government complaints or living individuals.

---

## 1. Overall Record Summary
- **Total Grievances:** {len(df_full)}
- **Unique Grievance IDs:** {df_full['grievance_id'].nunique()}
- **Exact Duplicate Complaint Texts:** {exact_duplicates}
- **Repeat Complaints:** {repeat_count} ({repeat_pct:.2f}%) — *Complies with the 35%–45% requirement*
- **Distinct Clusters:** {df_full['cluster_id'].nunique()} (32 systemic failure clusters + {int(df_full['cluster_id'].str.startswith('CLUST_ISOLATED').sum())} isolated one-off tickets)
- **Word Count Distribution:** Min = {int(word_counts.min())}, Mean = {word_counts.mean():.2f}, Max = {int(word_counts.max())} words

---

## 2. Department-Wise Distribution

| Department | Record Count | Percentage |
| :--- | :---: | :---: |
{dept_rows}
| **Total** | **{len(df_full)}** | **100.0%** |

---

## 3. Geographical Distribution across Districts

| District | Record Count | Percentage | Sample Localities |
| :--- | :---: | :---: | :--- |
{dist_rows}
| **Total** | **{len(df_full)}** | **100.0%** |

---

## 4. Underlying Root-Cause Distribution

| Root Cause ID | Classification Label | Complaint Count | Proportion |
| :--- | :--- | :---: | :---: |
{rc_rows}
| **Total** | | **{len(df_full)}** | **100.0%** |

---

## 5. Grievance Status & Resolution Durations

| Status | Count | Percentage | Avg Resolution Time |
| :--- | :---: | :---: | :---: |
{status_rows}
| **Total** | **{len(df_full)}** | **100.0%** | — |

---

## 6. Missing Value Analysis

| Field Name | Mandatory / Optional | Missing Count | Missing % |
| :--- | :---: | :---: | :---: |
{missing_rows}

---

## 7. Machine Learning Evaluation Compliance

- **No Information Leakage**: `model_input.csv` excludes `root_cause_id`, `root_cause_label`, and `cluster_id`.
- **Ground Truth Isolation**: `ground_truth.csv` contains exclusively `grievance_id`, `root_cause_id`, `root_cause_label`, `cluster_id`, and `is_repeat_complaint`.

---

## 8. Reproducibility & Regeneration

```bash
python scripts/generate_synthetic_data.py
python scripts/validate_synthetic_data.py
```
"""
    quality_report_path = OUTPUT_DIR / "dataset_quality_report.md"
    with open(quality_report_path, "w", encoding="utf-8") as f:
        f.write(quality_report)

    print("Generation completed successfully.")
    print(f"Total Records: {len(df_full)}")
    print(f"Exact Duplicate Texts: {exact_duplicates}")
    print(f"Repeat Complaints: {repeat_count} ({repeat_pct}%)")
    print(f"Files written to {OUTPUT_DIR}")

if __name__ == "__main__":
    build_dataset()
