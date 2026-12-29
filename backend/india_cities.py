"""Comprehensive directory of Indian cities and towns across all 28 states and 8 UTs."""

from __future__ import annotations

from typing import Any

# Climate archetype templates (realistic regional weather profiles)
_ARCHETYPES: dict[str, dict[str, Any]] = {
    "coastal_west": {
        "humidity": 74, "wind_ms": 4.4, "pressure": 1009,
        "condition": "Haze", "description": "warm coastal haze", "icon": "50d",
        "clouds": 30, "visibility": 7000,
    },
    "coastal_east": {
        "humidity": 76, "wind_ms": 4.8, "pressure": 1008,
        "condition": "Clouds", "description": "humid partly cloudy", "icon": "02d",
        "clouds": 45, "visibility": 7500,
    },
    "coastal_south": {
        "humidity": 80, "wind_ms": 3.8, "pressure": 1009,
        "condition": "Clouds", "description": "tropical scattered clouds", "icon": "03d",
        "clouds": 52, "visibility": 8000,
    },
    "plateau": {
        "humidity": 52, "wind_ms": 3.4, "pressure": 1013,
        "condition": "Clear", "description": "warm pleasant breeze", "icon": "02d",
        "clouds": 24, "visibility": 9500,
    },
    "plains": {
        "humidity": 48, "wind_ms": 2.9, "pressure": 1016,
        "condition": "Clear", "description": "mild hazy sun", "icon": "01d",
        "clouds": 14, "visibility": 6500,
    },
    "arid": {
        "humidity": 28, "wind_ms": 4.1, "pressure": 1015,
        "condition": "Clear", "description": "sunny and dry", "icon": "01d",
        "clouds": 5, "visibility": 9000,
    },
    "hill_north": {
        "humidity": 58, "wind_ms": 2.6, "pressure": 1020,
        "condition": "Clear", "description": "crisp mountain air", "icon": "01d",
        "clouds": 18, "visibility": 10000,
    },
    "hill_cold": {
        "humidity": 62, "wind_ms": 3.2, "pressure": 1022,
        "condition": "Clouds", "description": "chilly alpine breeze", "icon": "03d",
        "clouds": 42, "visibility": 9500,
    },
    "hill_south": {
        "humidity": 72, "wind_ms": 2.8, "pressure": 1017,
        "condition": "Clouds", "description": "cool misty hills", "icon": "03d",
        "clouds": 55, "visibility": 8500,
    },
    "northeast": {
        "humidity": 78, "wind_ms": 2.4, "pressure": 1013,
        "condition": "Clouds", "description": "soft overcast clouds", "icon": "04d",
        "clouds": 64, "visibility": 8000,
    },
    "island": {
        "humidity": 82, "wind_ms": 5.1, "pressure": 1009,
        "condition": "Rain", "description": "light island shower", "icon": "10d",
        "clouds": 62, "visibility": 8500,
    },
}


def _city(
    name: str,
    state: str,
    lat: float,
    lon: float,
    base_c: float,
    archetype: str,
) -> dict[str, Any]:
    template = _ARCHETYPES[archetype]
    return {
        "name": name,
        "country": "IN",
        "state": state,
        "lat": lat,
        "lon": lon,
        "tz": 19800,  # IST (UTC+5:30)
        "base_c": base_c,
        **template,
    }


# (name, state, lat, lon, base_c, archetype)
_RAW_INDIA_CITIES: list[tuple[str, str, float, float, float, str]] = [
    # Andhra Pradesh
    ("Visakhapatnam", "Andhra Pradesh", 17.6868, 83.2185, 28.4, "coastal_east"),
    ("Vijayawada", "Andhra Pradesh", 16.5062, 80.6480, 29.6, "plains"),
    ("Guntur", "Andhra Pradesh", 16.3067, 80.4365, 29.4, "plains"),
    ("Nellore", "Andhra Pradesh", 14.4426, 79.9865, 29.8, "coastal_east"),
    ("Kurnool", "Andhra Pradesh", 15.8281, 78.0373, 28.9, "plateau"),
    ("Tirupati", "Andhra Pradesh", 13.6288, 79.4192, 28.1, "plateau"),
    ("Rajahmundry", "Andhra Pradesh", 17.0005, 81.8040, 29.2, "coastal_east"),
    ("Kakinada", "Andhra Pradesh", 16.9891, 82.2475, 28.7, "coastal_east"),
    ("Kadapa", "Andhra Pradesh", 14.4673, 78.8242, 29.3, "plateau"),
    ("Anantapur", "Andhra Pradesh", 14.6819, 77.6006, 28.5, "plateau"),
    ("Eluru", "Andhra Pradesh", 16.7107, 81.0952, 29.0, "plains"),
    ("Ongole", "Andhra Pradesh", 15.5057, 80.0499, 29.5, "coastal_east"),
    ("Amaravati", "Andhra Pradesh", 16.5131, 80.5165, 29.5, "plains"),

    # Arunachal Pradesh
    ("Itanagar", "Arunachal Pradesh", 27.0844, 93.6053, 18.6, "northeast"),
    ("Tawang", "Arunachal Pradesh", 27.5861, 91.8594, 5.4, "hill_cold"),
    ("Pasighat", "Arunachal Pradesh", 28.0669, 95.3264, 19.2, "northeast"),
    ("Ziro", "Arunachal Pradesh", 27.5449, 93.8196, 13.5, "hill_north"),

    # Assam
    ("Guwahati", "Assam", 26.1445, 91.7362, 22.8, "northeast"),
    ("Silchar", "Assam", 24.8333, 92.7789, 23.4, "northeast"),
    ("Dibrugarh", "Assam", 27.4728, 94.9120, 21.6, "northeast"),
    ("Jorhat", "Assam", 26.7509, 94.2037, 22.1, "northeast"),
    ("Tezpur", "Assam", 26.6528, 92.7926, 22.5, "northeast"),
    ("Nagaon", "Assam", 26.3480, 92.6840, 22.7, "northeast"),
    ("Tinsukia", "Assam", 27.4886, 95.3558, 21.4, "northeast"),

    # Bihar
    ("Patna", "Bihar", 25.5941, 85.1376, 22.4, "plains"),
    ("Gaya", "Bihar", 24.7914, 85.0002, 22.8, "plains"),
    ("Bhagalpur", "Bihar", 25.2425, 86.9842, 22.9, "plains"),
    ("Muzaffarpur", "Bihar", 26.1209, 85.3647, 22.0, "plains"),
    ("Purnia", "Bihar", 25.7771, 87.4753, 22.3, "plains"),
    ("Darbhanga", "Bihar", 26.1542, 85.8918, 22.1, "plains"),
    ("Bihar Sharif", "Bihar", 25.1982, 85.5149, 22.6, "plains"),
    ("Arrah", "Bihar", 25.5541, 84.6665, 22.5, "plains"),
    ("Begusarai", "Bihar", 25.4182, 86.1272, 22.7, "plains"),

    # Chhattisgarh
    ("Raipur", "Chhattisgarh", 21.2514, 81.6296, 25.8, "plateau"),
    ("Bhilai", "Chhattisgarh", 21.1938, 81.3509, 25.6, "plateau"),
    ("Bilaspur", "Chhattisgarh", 22.0797, 82.1409, 25.1, "plateau"),
    ("Korba", "Chhattisgarh", 22.3595, 82.7501, 24.8, "plateau"),
    ("Durg", "Chhattisgarh", 21.1904, 81.2849, 25.7, "plateau"),
    ("Jagdalpur", "Chhattisgarh", 19.0748, 82.0086, 24.2, "plateau"),
    ("Ambikapur", "Chhattisgarh", 23.1189, 83.1955, 22.9, "plateau"),

    # Goa
    ("Panaji", "Goa", 15.4909, 73.8278, 28.6, "coastal_west"),
    ("Margao", "Goa", 15.2832, 73.9862, 28.8, "coastal_west"),
    ("Vasco da Gama", "Goa", 15.3982, 73.8113, 28.5, "coastal_west"),
    ("Mapusa", "Goa", 15.5937, 73.8142, 28.4, "coastal_west"),

    # Gujarat
    ("Ahmedabad", "Gujarat", 23.0225, 72.5714, 27.6, "arid"),
    ("Surat", "Gujarat", 21.1702, 72.8311, 28.8, "coastal_west"),
    ("Vadodara", "Gujarat", 22.3072, 73.1812, 27.4, "plains"),
    ("Rajkot", "Gujarat", 22.3039, 70.8022, 27.1, "arid"),
    ("Bhavnagar", "Gujarat", 21.7645, 72.1519, 28.0, "coastal_west"),
    ("Jamnagar", "Gujarat", 22.4707, 70.0577, 27.3, "coastal_west"),
    ("Gandhinagar", "Gujarat", 23.2156, 72.6369, 27.2, "arid"),
    ("Junagadh", "Gujarat", 21.5222, 70.4579, 26.9, "plateau"),
    ("Anand", "Gujarat", 22.5645, 72.9289, 27.5, "plains"),
    ("Navsari", "Gujarat", 20.9467, 72.9520, 28.6, "coastal_west"),
    ("Bhuj", "Gujarat", 23.2420, 69.6669, 26.8, "arid"),
    ("Dwarka", "Gujarat", 22.2442, 68.9685, 27.5, "coastal_west"),
    ("Somnath", "Gujarat", 20.8880, 70.4012, 28.1, "coastal_west"),
    ("Porbandar", "Gujarat", 21.6417, 69.6293, 27.9, "coastal_west"),
    ("Mehsana", "Gujarat", 23.5880, 72.3693, 27.0, "arid"),
    ("Morbi", "Gujarat", 22.8173, 70.8377, 27.2, "arid"),
    ("Nadiad", "Gujarat", 22.6916, 72.8634, 27.4, "plains"),
    ("Vapi", "Gujarat", 20.3714, 72.9056, 28.9, "coastal_west"),
    ("Bharuch", "Gujarat", 21.7051, 72.9959, 28.3, "coastal_west"),
    ("Gandhidham", "Gujarat", 23.0753, 70.1337, 27.7, "arid"),
    ("Palanpur", "Gujarat", 24.1724, 72.4346, 26.4, "arid"),
    ("Godhra", "Gujarat", 22.7788, 73.6143, 27.1, "plains"),
    ("Surendranagar", "Gujarat", 22.7284, 71.6370, 27.6, "arid"),
    ("Valsad", "Gujarat", 20.5992, 72.9342, 28.7, "coastal_west"),

    # Haryana
    ("Gurugram", "Haryana", 28.4595, 77.0266, 21.6, "plains"),
    ("Faridabad", "Haryana", 28.4089, 77.3178, 21.9, "plains"),
    ("Panipat", "Haryana", 29.3909, 76.9635, 20.8, "plains"),
    ("Ambala", "Haryana", 30.3782, 76.7767, 19.8, "plains"),
    ("Karnal", "Haryana", 29.6857, 76.9905, 20.5, "plains"),
    ("Hisar", "Haryana", 29.1492, 75.7217, 21.1, "arid"),
    ("Rohtak", "Haryana", 28.8955, 76.6066, 21.2, "plains"),
    ("Sonipat", "Haryana", 28.9931, 77.0151, 21.0, "plains"),
    ("Panchkula", "Haryana", 30.6942, 76.8606, 19.6, "plains"),
    ("Kurukshetra", "Haryana", 29.9695, 76.8783, 20.3, "plains"),

    # Himachal Pradesh
    ("Shimla", "Himachal Pradesh", 31.1048, 77.1734, 9.8, "hill_cold"),
    ("Manali", "Himachal Pradesh", 32.2396, 77.1887, 6.2, "hill_cold"),
    ("Dharamshala", "Himachal Pradesh", 32.2190, 76.3234, 12.4, "hill_north"),
    ("Kullu", "Himachal Pradesh", 31.9579, 77.1095, 11.1, "hill_north"),
    ("Solan", "Himachal Pradesh", 30.9045, 77.0967, 13.6, "hill_north"),
    ("Mandi", "Himachal Pradesh", 31.7087, 76.9320, 14.2, "hill_north"),
    ("Kasauli", "Himachal Pradesh", 30.9013, 76.9649, 12.0, "hill_north"),
    ("Dalhousie", "Himachal Pradesh", 32.5387, 75.9710, 8.7, "hill_cold"),

    # Jharkhand
    ("Ranchi", "Jharkhand", 23.3441, 85.3096, 22.8, "plateau"),
    ("Jamshedpur", "Jharkhand", 22.8046, 86.2029, 25.4, "plateau"),
    ("Dhanbad", "Jharkhand", 23.7957, 86.4304, 24.3, "plateau"),
    ("Bokaro", "Jharkhand", 23.6693, 86.1511, 24.1, "plateau"),
    ("Deoghar", "Jharkhand", 24.4820, 86.6952, 23.6, "plateau"),
    ("Hazaribagh", "Jharkhand", 23.9925, 85.3637, 22.4, "plateau"),

    # Karnataka (Bengaluru is already defined in core DEMO_CITIES)
    ("Mysuru", "Karnataka", 12.2958, 76.6394, 24.8, "plateau"),
    ("Mangaluru", "Karnataka", 12.9141, 74.8560, 28.9, "coastal_west"),
    ("Hubballi", "Karnataka", 15.3647, 75.1240, 26.2, "plateau"),
    ("Dharwad", "Karnataka", 15.4589, 75.0078, 25.8, "plateau"),
    ("Belagavi", "Karnataka", 15.8497, 74.4977, 25.4, "plateau"),
    ("Kalaburagi", "Karnataka", 17.3297, 76.8343, 28.1, "plateau"),
    ("Davanagere", "Karnataka", 14.4644, 75.9218, 26.5, "plateau"),
    ("Ballari", "Karnataka", 15.1394, 76.9214, 28.4, "plateau"),
    ("Shivamogga", "Karnataka", 13.9299, 75.5681, 25.6, "plateau"),
    ("Tumakuru", "Karnataka", 13.3379, 77.1173, 24.9, "plateau"),
    ("Udupi", "Karnataka", 13.3409, 74.7421, 28.7, "coastal_west"),
    ("Hampi", "Karnataka", 15.3350, 76.4600, 28.0, "plateau"),
    ("Madikeri", "Karnataka", 12.4244, 75.7382, 19.6, "hill_south"),

    # Kerala
    ("Kochi", "Kerala", 9.9312, 76.2673, 29.1, "coastal_south"),
    ("Thiruvananthapuram", "Kerala", 8.5241, 76.9366, 28.8, "coastal_south"),
    ("Kozhikode", "Kerala", 11.2588, 75.7804, 29.0, "coastal_south"),
    ("Thrissur", "Kerala", 10.5276, 76.2144, 28.6, "coastal_south"),
    ("Kollam", "Kerala", 8.8932, 76.6141, 28.9, "coastal_south"),
    ("Alappuzha", "Kerala", 9.4981, 76.3388, 29.2, "coastal_south"),
    ("Kannur", "Kerala", 11.8745, 75.3704, 28.7, "coastal_south"),
    ("Palakkad", "Kerala", 10.7867, 76.6548, 29.4, "plateau"),
    ("Kottayam", "Kerala", 9.5916, 76.5222, 28.4, "coastal_south"),
    ("Munnar", "Kerala", 10.0889, 77.0595, 16.2, "hill_south"),
    ("Wayanad", "Kerala", 11.6854, 76.1320, 20.5, "hill_south"),

    # Madhya Pradesh
    ("Indore", "Madhya Pradesh", 22.7196, 75.8577, 25.1, "plateau"),
    ("Bhopal", "Madhya Pradesh", 23.2599, 77.4126, 24.4, "plateau"),
    ("Jabalpur", "Madhya Pradesh", 23.1815, 79.9864, 24.8, "plateau"),
    ("Gwalior", "Madhya Pradesh", 26.2183, 78.1828, 22.7, "plains"),
    ("Ujjain", "Madhya Pradesh", 23.1765, 75.7885, 25.0, "plateau"),
    ("Sagar", "Madhya Pradesh", 23.8388, 78.7378, 23.9, "plateau"),
    ("Dewas", "Madhya Pradesh", 22.9676, 76.0534, 25.0, "plateau"),
    ("Satna", "Madhya Pradesh", 24.6005, 80.8322, 23.5, "plains"),
    ("Rewa", "Madhya Pradesh", 24.5362, 81.3037, 23.6, "plains"),
    ("Ratlam", "Madhya Pradesh", 23.3315, 75.0367, 25.2, "plateau"),
    ("Khajuraho", "Madhya Pradesh", 24.8318, 79.9199, 23.8, "plains"),
    ("Pachmarhi", "Madhya Pradesh", 22.4674, 78.4346, 19.2, "hill_south"),

    # Maharashtra (Mumbai is already defined in core DEMO_CITIES)
    ("Pune", "Maharashtra", 18.5204, 73.8567, 25.4, "plateau"),
    ("Nagpur", "Maharashtra", 21.1458, 79.0882, 26.8, "plateau"),
    ("Nashik", "Maharashtra", 19.9975, 73.7898, 24.9, "plateau"),
    ("Thane", "Maharashtra", 19.2183, 72.9781, 29.4, "coastal_west"),
    ("Navi Mumbai", "Maharashtra", 19.0330, 73.0297, 29.5, "coastal_west"),
    ("Chhatrapati Sambhajinagar", "Maharashtra", 19.8762, 75.3433, 26.2, "plateau"),
    ("Solapur", "Maharashtra", 17.6599, 75.9064, 27.6, "plateau"),
    ("Kolhapur", "Maharashtra", 16.7050, 74.2433, 25.9, "plateau"),
    ("Amravati", "Maharashtra", 20.9374, 77.7796, 26.9, "plateau"),
    ("Sangli", "Maharashtra", 16.8524, 74.5815, 26.1, "plateau"),
    ("Jalgaon", "Maharashtra", 21.0077, 75.5626, 27.2, "plateau"),
    ("Akola", "Maharashtra", 20.7002, 77.0082, 27.1, "plateau"),
    ("Latur", "Maharashtra", 18.4088, 76.5604, 26.7, "plateau"),
    ("Nanded", "Maharashtra", 19.1383, 77.3210, 27.0, "plateau"),
    ("Ahmednagar", "Maharashtra", 19.0948, 74.7480, 25.6, "plateau"),
    ("Satara", "Maharashtra", 17.6805, 74.0183, 24.7, "plateau"),
    ("Ratnagiri", "Maharashtra", 16.9902, 73.3120, 28.5, "coastal_west"),
    ("Lonavala", "Maharashtra", 18.7557, 73.4091, 21.8, "hill_south"),
    ("Mahabaleshwar", "Maharashtra", 17.9307, 73.6477, 18.4, "hill_south"),
    ("Shirdi", "Maharashtra", 19.7645, 74.4762, 25.3, "plateau"),

    # Manipur
    ("Imphal", "Manipur", 24.8170, 93.9368, 19.8, "northeast"),

    # Meghalaya
    ("Shillong", "Meghalaya", 25.5788, 91.8933, 15.2, "northeast"),
    ("Cherrapunji", "Meghalaya", 25.2702, 91.7323, 14.6, "northeast"),

    # Mizoram
    ("Aizawl", "Mizoram", 23.7271, 92.7176, 18.4, "northeast"),

    # Nagaland
    ("Kohima", "Nagaland", 25.6751, 94.1086, 16.5, "northeast"),
    ("Dimapur", "Nagaland", 25.9091, 93.7266, 22.1, "northeast"),

    # Odisha
    ("Bhubaneswar", "Odisha", 20.2961, 85.8245, 27.9, "coastal_east"),
    ("Cuttack", "Odisha", 20.4625, 85.8830, 27.8, "coastal_east"),
    ("Rourkela", "Odisha", 22.2604, 84.8536, 24.9, "plateau"),
    ("Puri", "Odisha", 19.8135, 85.8312, 28.2, "coastal_east"),
    ("Sambalpur", "Odisha", 21.4669, 83.9812, 26.2, "plateau"),
    ("Brahmapur", "Odisha", 19.3150, 84.7941, 28.0, "coastal_east"),
    ("Balasore", "Odisha", 21.4934, 86.9135, 27.1, "coastal_east"),

    # Punjab
    ("Ludhiana", "Punjab", 30.9010, 75.8573, 19.4, "plains"),
    ("Amritsar", "Punjab", 31.6340, 74.8723, 18.6, "plains"),
    ("Jalandhar", "Punjab", 31.3260, 75.5762, 19.0, "plains"),
    ("Patiala", "Punjab", 30.3398, 76.3869, 19.8, "plains"),
    ("Bathinda", "Punjab", 30.2110, 74.9455, 20.1, "arid"),
    ("Mohali", "Punjab", 30.7046, 76.7179, 19.5, "plains"),
    ("Pathankot", "Punjab", 32.2643, 75.6421, 18.1, "plains"),

    # Rajasthan
    ("Jaipur", "Rajasthan", 26.9124, 75.7873, 24.6, "arid"),
    ("Jodhpur", "Rajasthan", 26.2389, 73.0243, 26.2, "arid"),
    ("Udaipur", "Rajasthan", 24.5854, 73.7125, 24.8, "plateau"),
    ("Kota", "Rajasthan", 25.2138, 75.8648, 25.5, "arid"),
    ("Ajmer", "Rajasthan", 26.4499, 74.6399, 24.4, "arid"),
    ("Bikaner", "Rajasthan", 28.0229, 73.3119, 25.9, "arid"),
    ("Jaisalmer", "Rajasthan", 26.9157, 70.9083, 26.8, "arid"),
    ("Alwar", "Rajasthan", 27.5530, 76.6346, 23.2, "arid"),
    ("Bharatpur", "Rajasthan", 27.2152, 77.5030, 22.9, "plains"),
    ("Bhilwara", "Rajasthan", 25.3407, 74.6313, 24.9, "arid"),
    ("Mount Abu", "Rajasthan", 24.5926, 72.7156, 17.8, "hill_south"),
    ("Pushkar", "Rajasthan", 26.4897, 74.5511, 24.3, "arid"),
    ("Sikar", "Rajasthan", 27.6094, 75.1399, 23.8, "arid"),
    ("Sri Ganganagar", "Rajasthan", 29.9038, 73.8772, 21.8, "arid"),

    # Sikkim
    ("Gangtok", "Sikkim", 27.3389, 88.6065, 11.4, "hill_north"),
    ("Pelling", "Sikkim", 27.3198, 88.2400, 9.8, "hill_cold"),

    # Tamil Nadu
    ("Chennai", "Tamil Nadu", 13.0827, 80.2707, 29.9, "coastal_east"),
    ("Coimbatore", "Tamil Nadu", 11.0168, 76.9558, 27.1, "plateau"),
    ("Madurai", "Tamil Nadu", 9.9252, 78.1198, 29.6, "plateau"),
    ("Tiruchirappalli", "Tamil Nadu", 10.7905, 78.7047, 29.4, "plateau"),
    ("Salem", "Tamil Nadu", 11.6643, 78.1460, 27.8, "plateau"),
    ("Tirunelveli", "Tamil Nadu", 8.7139, 77.7567, 29.2, "plateau"),
    ("Erode", "Tamil Nadu", 11.3410, 77.7172, 28.1, "plateau"),
    ("Vellore", "Tamil Nadu", 12.9165, 79.1325, 28.5, "plateau"),
    ("Thoothukudi", "Tamil Nadu", 8.7642, 78.1348, 29.4, "coastal_east"),
    ("Thanjavur", "Tamil Nadu", 10.7870, 79.1378, 29.2, "coastal_east"),
    ("Kanyakumari", "Tamil Nadu", 8.0883, 77.5385, 28.9, "coastal_south"),
    ("Rameswaram", "Tamil Nadu", 9.2876, 79.3129, 29.5, "coastal_east"),
    ("Kodaikanal", "Tamil Nadu", 10.2381, 77.4892, 14.8, "hill_south"),
    ("Udhagamandalam", "Tamil Nadu", 11.4102, 76.6950, 14.2, "hill_south"),

    # Telangana
    ("Hyderabad", "Telangana", 17.3850, 78.4867, 27.4, "plateau"),
    ("Warangal", "Telangana", 17.9689, 79.5941, 27.8, "plateau"),
    ("Nizamabad", "Telangana", 18.6725, 78.0941, 27.6, "plateau"),
    ("Khammam", "Telangana", 17.2473, 80.1514, 28.1, "plateau"),
    ("Karimnagar", "Telangana", 18.4386, 79.1288, 27.9, "plateau"),
    ("Secunderabad", "Telangana", 17.4399, 78.4983, 27.3, "plateau"),

    # Tripura
    ("Agartala", "Tripura", 23.8315, 91.2868, 23.7, "northeast"),

    # Uttar Pradesh
    ("Lucknow", "Uttar Pradesh", 26.8467, 80.9462, 21.8, "plains"),
    ("Kanpur", "Uttar Pradesh", 26.4499, 80.3319, 22.1, "plains"),
    ("Varanasi", "Uttar Pradesh", 25.3176, 82.9739, 22.6, "plains"),
    ("Agra", "Uttar Pradesh", 27.1767, 78.0081, 22.3, "plains"),
    ("Noida", "Uttar Pradesh", 28.5355, 77.3910, 21.7, "plains"),
    ("Ghaziabad", "Uttar Pradesh", 28.6692, 77.4538, 21.6, "plains"),
    ("Prayagraj", "Uttar Pradesh", 25.4358, 81.8463, 22.7, "plains"),
    ("Meerut", "Uttar Pradesh", 28.9845, 77.7064, 20.9, "plains"),
    ("Bareilly", "Uttar Pradesh", 28.3670, 79.4304, 21.0, "plains"),
    ("Aligarh", "Uttar Pradesh", 27.8974, 78.0880, 21.8, "plains"),
    ("Moradabad", "Uttar Pradesh", 28.8386, 78.7733, 20.8, "plains"),
    ("Saharanpur", "Uttar Pradesh", 29.9680, 77.5552, 19.9, "plains"),
    ("Gorakhpur", "Uttar Pradesh", 26.7606, 83.3732, 22.2, "plains"),
    ("Ayodhya", "Uttar Pradesh", 26.7922, 82.1998, 22.0, "plains"),
    ("Jhansi", "Uttar Pradesh", 25.4484, 78.5685, 23.6, "plateau"),
    ("Mathura", "Uttar Pradesh", 27.4924, 77.6737, 22.1, "plains"),
    ("Vrindavan", "Uttar Pradesh", 27.5806, 77.7006, 22.0, "plains"),
    ("Firozabad", "Uttar Pradesh", 27.1591, 78.3957, 22.2, "plains"),

    # Uttarakhand
    ("Dehradun", "Uttarakhand", 30.3165, 78.0322, 17.6, "hill_north"),
    ("Haridwar", "Uttarakhand", 29.9457, 78.1642, 19.2, "plains"),
    ("Rishikesh", "Uttarakhand", 30.0869, 78.2676, 18.4, "hill_north"),
    ("Nainital", "Uttarakhand", 29.3919, 79.4542, 11.2, "hill_cold"),
    ("Mussoorie", "Uttarakhand", 30.4598, 78.0644, 10.6, "hill_cold"),
    ("Haldwani", "Uttarakhand", 29.2183, 79.5130, 18.9, "plains"),
    ("Roorkee", "Uttarakhand", 29.8543, 77.8880, 19.5, "plains"),
    ("Almora", "Uttarakhand", 29.5892, 79.6467, 12.1, "hill_north"),
    ("Kedarnath", "Uttarakhand", 30.7346, 79.0669, 2.8, "hill_cold"),
    ("Badrinath", "Uttarakhand", 30.7433, 79.4938, 3.4, "hill_cold"),

    # West Bengal
    ("Kolkata", "West Bengal", 22.5726, 88.3639, 26.7, "coastal_east"),
    ("Howrah", "West Bengal", 22.5958, 88.2636, 26.8, "coastal_east"),
    ("Darjeeling", "West Bengal", 27.0410, 88.2663, 10.4, "hill_cold"),
    ("Siliguri", "West Bengal", 26.7271, 88.3953, 21.8, "northeast"),
    ("Asansol", "West Bengal", 23.6739, 86.9524, 24.9, "plateau"),
    ("Durgapur", "West Bengal", 23.5204, 87.3119, 25.1, "plateau"),
    ("Kharagpur", "West Bengal", 22.3460, 87.2320, 26.2, "plains"),
    ("Kalimpong", "West Bengal", 27.0594, 88.4695, 12.6, "hill_north"),
    ("Digha", "West Bengal", 21.6266, 87.5074, 27.4, "coastal_east"),

    # Union Territories
    # Andaman and Nicobar Islands
    ("Port Blair", "Andaman and Nicobar Islands", 11.6234, 92.7265, 28.4, "island"),

    # Chandigarh
    ("Chandigarh", "Chandigarh", 30.7333, 76.7794, 19.6, "plains"),

    # Dadra and Nagar Haveli and Daman and Diu
    ("Daman", "Dadra and Nagar Haveli and Daman and Diu", 20.3974, 72.8328, 28.8, "coastal_west"),
    ("Diu", "Dadra and Nagar Haveli and Daman and Diu", 20.7144, 70.9874, 28.2, "coastal_west"),
    ("Silvassa", "Dadra and Nagar Haveli and Daman and Diu", 20.2763, 73.0083, 28.4, "coastal_west"),

    # Delhi (core "delhi" is already in DEMO_CITIES)
    ("New Delhi", "Delhi", 28.6139, 77.2090, 21.3, "plains"),

    # Jammu and Kashmir
    ("Srinagar", "Jammu and Kashmir", 34.0837, 74.7973, 6.8, "hill_cold"),
    ("Jammu", "Jammu and Kashmir", 32.7266, 74.8570, 17.4, "plains"),
    ("Gulmarg", "Jammu and Kashmir", 34.0484, 74.3805, 1.5, "hill_cold"),
    ("Pahalgam", "Jammu and Kashmir", 34.0161, 75.3150, 3.2, "hill_cold"),
    ("Anantnag", "Jammu and Kashmir", 33.7311, 75.1487, 6.2, "hill_cold"),

    # Ladakh
    ("Leh", "Ladakh", 34.1526, 77.5771, -2.4, "hill_cold"),
    ("Kargil", "Ladakh", 34.5539, 76.1349, -1.8, "hill_cold"),

    # Lakshadweep
    ("Kavaratti", "Lakshadweep", 10.5593, 72.6358, 29.1, "island"),

    # Puducherry
    ("Puducherry", "Puducherry", 11.9416, 79.8083, 29.4, "coastal_east"),
    ("Karaikal", "Puducherry", 10.9254, 79.8380, 29.2, "coastal_east"),
]

INDIA_CITIES: dict[str, dict[str, Any]] = {
    name.lower(): _city(name, state, lat, lon, base_c, archetype)
    for name, state, lat, lon, base_c, archetype in _RAW_INDIA_CITIES
}

# Common alternative/legacy spellings mapped to canonical city keys
CITY_ALIASES: dict[str, str] = {
    "bangalore": "bengaluru",
    "bombay": "mumbai",
    "calcutta": "kolkata",
    "madras": "chennai",
    "gurgaon": "gurugram",
    "baroda": "vadodara",
    "cochin": "kochi",
    "trivandrum": "thiruvananthapuram",
    "calicut": "kozhikode",
    "alleppey": "alappuzha",
    "allahabad": "prayagraj",
    "benaras": "varanasi",
    "banaras": "varanasi",
    "kashi": "varanasi",
    "faizabad": "ayodhya",
    "mysore": "mysuru",
    "mangalore": "mangaluru",
    "hubli": "hubballi",
    "belgaum": "belagavi",
    "gulbarga": "kalaburagi",
    "bellary": "ballari",
    "shimoga": "shivamogga",
    "tumkur": "tumakuru",
    "coorg": "madikeri",
    "pondicherry": "puducherry",
    "pondy": "puducherry",
    "vizag": "visakhapatnam",
    "waltair": "visakhapatnam",
    "trichy": "tiruchirappalli",
    "tuticorin": "thoothukudi",
    "tanjore": "thanjavur",
    "ooty": "udhagamandalam",
    "aurangabad": "chhatrapati sambhajinagar",
    "sambhajinagar": "chhatrapati sambhajinagar",
    "poona": "pune",
    "simla": "shimla",
    "gauhati": "guwahati",
    "berhampur": "brahmapur",
    "kutch": "bhuj",
    "bhuj-kutch": "bhuj",
    "panchmahal": "godhra",
    "ahmedbad": "ahmedabad",
    "ahemdabad": "ahmedabad",
    "ahmadabad": "ahmedabad",
    "amdavad": "ahmedabad",
    "banglore": "bengaluru",
    "bengalore": "bengaluru",
    "dehli": "delhi",
    "dilli": "delhi",
    "hydrabad": "hyderabad",
    "hyderbad": "hyderabad",
    "chenai": "chennai",
    "kolkatta": "kolkata",
    "kolkta": "kolkata",
    "vadodra": "vadodara",
    "mubai": "mumbai",
    "mumbi": "mumbai",
    "nasik": "nashik",
    "goa": "panaji",
    "andaman": "port blair",
    "kashmir": "srinagar",
}
