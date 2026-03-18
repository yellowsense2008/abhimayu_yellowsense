🚨 1. FUEL PUMP FRAUD DETECTION (lines 56-304)
AI/ML Anomaly Detection:
Model Architecture: Hybrid approach using Random Forest + LSTM neural networks (line 273)
How it works:
Random Forest analyzes multiple features: flow rate, dispensing volume, calibration data, historical patterns
LSTM (Long Short-Term Memory) captures time-series patterns in fuel dispensing behavior
ML Score (line 267): 0-100 confidence score indicating fraud probability
Example: Pump-03 has 92% confidence → "Dispensing 12% less than calibrated"
Example: Pump-17 has 88% confidence → "Flow rate manipulation detected"
Model training frequency: Periodically retrained with new fraud cases (line 273)
IoT Security:
Encrypted Communication (line 292): All sensor data transmitted using AES-256 encryption
Real-time Monitoring:
IoT sensors send heartbeat every 2 seconds (line 296)
Sensor integrity checks ensure no tampering
Cloud connectivity status tracked (Connected status in line 58-60)
Monitored Parameters:
Flow rate sensors
Calibration drift detection
Volume dispensed vs. amount charged
Geofencing Alerts (lines 283-287):
GPS-based location verification
Checks if pump location matches registered station coordinates
Status indicators:
OK: Pump within authorized boundary
ALERT: Pump moved or GPS signal manipulation detected (line 59 - Pump-17)
Prevents fraudsters from moving or cloning pump devices
💳 2. PAYMENT FRAUD DETECTION (lines 63-407)
AI-Based Fraud Scoring (lines 341-360):
Risk Score: 0-100 calculated in real-time for each transaction
Model inputs:
Transaction amount vs. user's typical spending
Geographic location velocity (impossible travel detection)
Device characteristics
Time of transaction
Merchant category
Examples:
TXN-8923: Score 95 → ₹25,000 (abnormally high) → BLOCKED
TXN-8924: Score 22 → ₹600 (normal) → APPROVED
TXN-8925: Score 78 → ₹15,000 (suspicious) → REVIEW
Behavioral Biometrics (lines 362-371):
Continuous authentication beyond just password
Analyzes:
Typing patterns (keystroke dynamics)
Mouse movement patterns
Touch pressure on mobile screens
Navigation behavior in the app
Statuses:
PASSED: Behavioral patterns match the legitimate user
FAILED: Patterns don't match (indicates account takeover)
SUSPICIOUS: Partial match requiring additional verification
Device Attestation (lines 373-382):
What it does: Verifies the device is genuine and not compromised
Checks:
Device is not rooted/jailbroken
No malware or screen recording apps detected
Operating system integrity verified
App hasn't been tampered with or repackaged
Statuses:
VERIFIED: Device passes all security checks
COMPROMISED: Rooted device or malware detected
UNVERIFIED: Unable to confirm device integrity
3D Secure (3DS) (line 387):
Adds extra authentication layer (OTP, biometric)
Bank verifies cardholder identity before approving transaction
Reduces card-not-present fraud by 70-80%
Tokenization (lines 337-338, 386):
What it does: Replaces actual card number with a random token
Example: 4532 1234 5678 9010 → ****1234 (token: TK_9a8b7c6d)
Even if database is breached, tokens are useless without the vault
Lock icon 🔒 indicates tokenization active


🎁 3. LOYALTY FRAUD DETECTION (lines 103-533)
Multi-Factor Authentication (MFA) (lines 449-464):
Requirement: Mandatory for redemptions > ₹5,000
Factors:
Something you know (password)
Something you have (OTP on phone)
Something you are (biometric)
Example: Account PC-78923 has MFA disabled → High risk (score 88)
Device Fingerprinting (lines 467-478):
Creates unique identifier for each device based on:
Browser version, screen resolution, installed fonts
Hardware specs (GPU, CPU)
Operating system details
Timezone, language settings
Fraud detection:
Normal: 1 device from India (account SF-12456)
Suspicious: 3 devices from Russia, India, USA (account PC-78923) → Likely account sharing/theft
IP Reputation Checking (lines 483-499):
Blacklist databases: Checks IP against known VPN/proxy/Tor exit nodes
Geographic analysis: Flags IPs from high-risk countries
Example: PC-78923 shows "VPN/Proxy Detected" → User hiding real location → High fraud risk
Action: Block VPN users from redeeming points to prevent fraud rings
Graph Analytics - Fraud Ring Detection (lines 503-513):
AI Graph Networks analyze relationships between accounts
Connections analyzed:
Shared devices
Same IP addresses
Similar redemption patterns
Linked payment methods
Same shipping addresses
Example: PC-78923 → "Part of fraud ring (12 accounts)" → All 12 accounts flagged
Technique: Uses Graph Neural Networks (GNN) to detect clusters
Time-Based Restrictions (lines 517-527):
Rate limiting: Max 1 redemption per day
Velocity checks: Prevents rapid point accumulation/redemption
Example: PC-78923 shows "5/1 limit exceeded" → Automated bot detected
Business rule: Natural users don't redeem 5 times in one day



In BPCL's case, loyalty programs are reward systems where customers earn points for every fuel purchase and can redeem them for benefits.

BPCL's Loyalty Programs:
PetroCard - For retail customers
SmartFleet - For commercial vehicle fleets
Speed Pass - Digital loyalty program