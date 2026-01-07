"""
US Census name data scraper and generator.

Uses census surname data and SSA baby names for realistic name distributions.
"""

import json
import random
from pathlib import Path
from typing import List, Tuple, Optional, Dict
import logging

logger = logging.getLogger(__name__)

# Fallback data based on US Census 2010 and SSA 2023 data
# Top surnames with approximate frequency weights
TOP_SURNAMES = [
    ("Smith", 2442977), ("Johnson", 1932812), ("Williams", 1625252),
    ("Brown", 1437026), ("Jones", 1425470), ("Garcia", 1166120),
    ("Miller", 1161437), ("Davis", 1116357), ("Rodriguez", 1094924),
    ("Martinez", 1060159), ("Hernandez", 1043281), ("Lopez", 874523),
    ("Gonzalez", 841025), ("Wilson", 801882), ("Anderson", 784404),
    ("Thomas", 756142), ("Taylor", 751209), ("Moore", 724374),
    ("Jackson", 708099), ("Martin", 702625), ("Lee", 693023),
    ("Perez", 681645), ("Thompson", 664644), ("White", 660491),
    ("Harris", 624252), ("Sanchez", 612752), ("Clark", 562679),
    ("Ramirez", 557423), ("Lewis", 531781), ("Robinson", 529821),
    ("Walker", 523129), ("Young", 484447), ("Allen", 482607),
    ("King", 465422), ("Wright", 458980), ("Scott", 439530),
    ("Torres", 437813), ("Nguyen", 437645), ("Hill", 434827),
    ("Flores", 433969), ("Green", 430182), ("Adams", 427240),
    ("Nelson", 424958), ("Baker", 419586), ("Hall", 407076),
    ("Rivera", 406741), ("Campbell", 386157), ("Mitchell", 385981),
    ("Carter", 376966), ("Roberts", 376014), ("Gomez", 356187),
    ("Phillips", 355257), ("Evans", 355080), ("Turner", 351625),
    ("Diaz", 349248), ("Parker", 347322), ("Cruz", 340219),
    ("Edwards", 333316), ("Collins", 332899), ("Reyes", 327393),
    ("Stewart", 326796), ("Morris", 323302), ("Morales", 316025),
    ("Murphy", 307925), ("Cook", 306125), ("Rogers", 303834),
    ("Gutierrez", 302788), ("Ortiz", 300423), ("Morgan", 298764),
    ("Cooper", 297392), ("Peterson", 296261), ("Bailey", 289518),
    ("Reed", 287583), ("Kelly", 286578), ("Howard", 284168),
    ("Ramos", 282965), ("Kim", 282821), ("Cox", 281176),
    ("Ward", 276800), ("Richardson", 276091), ("Watson", 273408),
    ("Brooks", 273137), ("Chavez", 271831), ("Wood", 270203),
    ("James", 269711), ("Bennett", 268056), ("Gray", 267679),
    ("Mendoza", 267553), ("Ruiz", 266980), ("Hughes", 263357),
    ("Price", 262859), ("Alvarez", 261339), ("Castillo", 257882),
    ("Sanders", 256468), ("Patel", 253368), ("Myers", 247478),
    ("Long", 245711), ("Ross", 245506), ("Foster", 244858),
]

# Top male first names (SSA 2023)
TOP_MALE_NAMES = [
    ("Liam", 20456), ("Noah", 18621), ("Oliver", 15340),
    ("James", 14773), ("Elijah", 13974), ("William", 13568),
    ("Henry", 13453), ("Lucas", 13448), ("Benjamin", 13345),
    ("Theodore", 12569), ("Jack", 12167), ("Levi", 11912),
    ("Alexander", 11723), ("Mason", 11481), ("Ethan", 11163),
    ("Daniel", 10958), ("Sebastian", 10863), ("Michael", 10709),
    ("Logan", 10538), ("Owen", 10493), ("Samuel", 10426),
    ("Jacob", 10244), ("Asher", 10188), ("Aiden", 10065),
    ("John", 9853), ("Joseph", 9686), ("Wyatt", 9678),
    ("David", 9586), ("Leo", 9482), ("Luke", 9462),
    ("Julian", 9371), ("Hudson", 9163), ("Grayson", 9047),
    ("Matthew", 8865), ("Ezra", 8801), ("Gabriel", 8698),
    ("Carter", 8690), ("Isaac", 8580), ("Jayden", 8365),
    ("Maverick", 8314), ("Dylan", 8265), ("Anthony", 7934),
    ("Thomas", 7856), ("Lincoln", 7823), ("Josiah", 7618),
    ("Caleb", 7483), ("Christopher", 7377), ("Andrew", 7293),
    ("Miles", 7291), ("Joshua", 7211), ("Nathan", 7163),
]

# Top female first names (SSA 2023)
TOP_FEMALE_NAMES = [
    ("Olivia", 16573), ("Emma", 14435), ("Charlotte", 12891),
    ("Amelia", 12748), ("Sophia", 12456), ("Mia", 11598),
    ("Isabella", 11201), ("Ava", 11087), ("Evelyn", 10165),
    ("Luna", 9821), ("Harper", 9314), ("Sofia", 9123),
    ("Camila", 8842), ("Eleanor", 8681), ("Elizabeth", 8486),
    ("Violet", 8215), ("Scarlett", 8073), ("Emily", 7879),
    ("Hazel", 7822), ("Lily", 7739), ("Gianna", 7632),
    ("Aurora", 7458), ("Penelope", 7295), ("Aria", 7253),
    ("Chloe", 7213), ("Layla", 7104), ("Mila", 6873),
    ("Ellie", 6821), ("Nora", 6768), ("Avery", 6751),
    ("Riley", 6689), ("Zoey", 6631), ("Stella", 6589),
    ("Abigail", 6527), ("Ivy", 6486), ("Emilia", 6432),
    ("Isla", 6398), ("Grace", 6354), ("Willow", 6287),
    ("Ella", 6165), ("Hannah", 5987), ("Addison", 5876),
    ("Natalie", 5734), ("Leah", 5698), ("Maya", 5643),
    ("Eliana", 5589), ("Paisley", 5476), ("Elena", 5432),
    ("Naomi", 5398), ("Aaliyah", 5345), ("Madelyn", 5287),
]


class CensusNameScraper:
    """
    Generates realistic names based on US Census and SSA data.
    
    Uses weighted random selection to match real demographic distributions.
    """
    
    def __init__(self, cache_dir: Optional[Path] = None):
        self.cache_dir = Path(cache_dir) if cache_dir else None
        self.surnames = TOP_SURNAMES
        self.male_names = TOP_MALE_NAMES
        self.female_names = TOP_FEMALE_NAMES
        
        # Calculate total weights for normalization
        self.surname_total = sum(w for _, w in self.surnames)
        self.male_total = sum(w for _, w in self.male_names)
        self.female_total = sum(w for _, w in self.female_names)
        
        # Load extended data if available
        if self.cache_dir:
            self._load_cached_data()
    
    def _load_cached_data(self):
        """Load extended name data from cache if available."""
        if not self.cache_dir:
            return
        
        surnames_file = self.cache_dir / "surnames.json"
        male_file = self.cache_dir / "male_names.json"
        female_file = self.cache_dir / "female_names.json"
        
        try:
            if surnames_file.exists():
                with open(surnames_file) as f:
                    data = json.load(f)
                    self.surnames = [(n, w) for n, w in data]
                    self.surname_total = sum(w for _, w in self.surnames)
            
            if male_file.exists():
                with open(male_file) as f:
                    data = json.load(f)
                    self.male_names = [(n, w) for n, w in data]
                    self.male_total = sum(w for _, w in self.male_names)
            
            if female_file.exists():
                with open(female_file) as f:
                    data = json.load(f)
                    self.female_names = [(n, w) for n, w in data]
                    self.female_total = sum(w for _, w in self.female_names)
                    
        except Exception as e:
            logger.warning(f"Failed to load cached name data: {e}")
    
    def get_surname(self) -> str:
        """Get a random surname weighted by frequency."""
        names, weights = zip(*self.surnames)
        return random.choices(names, weights=weights)[0]
    
    def get_first_name(self, gender: Optional[str] = None) -> str:
        """
        Get a random first name weighted by frequency.
        
        Args:
            gender: "male", "female", or None for random
        """
        if gender is None:
            gender = random.choice(["male", "female"])
        
        if gender.lower() == "male":
            names, weights = zip(*self.male_names)
        else:
            names, weights = zip(*self.female_names)
        
        return random.choices(names, weights=weights)[0]
    
    def get_full_name(self, gender: Optional[str] = None) -> Tuple[str, str, str]:
        """
        Get a full name (first, last, full).
        
        Args:
            gender: "male", "female", or None for random
            
        Returns:
            Tuple of (first_name, last_name, full_name)
        """
        first = self.get_first_name(gender)
        last = self.get_surname()
        return first, last, f"{first} {last}"
    
    def generate_names(self, count: int, gender_ratio: float = 0.5) -> List[Tuple[str, str, str]]:
        """
        Generate multiple full names.
        
        Args:
            count: Number of names to generate
            gender_ratio: Proportion of male names (0-1)
            
        Returns:
            List of (first_name, last_name, full_name) tuples
        """
        names = []
        for _ in range(count):
            gender = "male" if random.random() < gender_ratio else "female"
            names.append(self.get_full_name(gender))
        return names
    
    def generate_email(self, first_name: str, last_name: str, domain: str) -> str:
        """
        Generate an email address.
        
        Uses various common email patterns:
        - first.last@domain
        - firstl@domain
        - first@domain
        - flast@domain
        """
        patterns = [
            f"{first_name.lower()}.{last_name.lower()}",
            f"{first_name.lower()}{last_name[0].lower()}",
            f"{first_name.lower()}",
            f"{first_name[0].lower()}{last_name.lower()}",
            f"{first_name.lower()}.{last_name[0].lower()}",
            f"{first_name.lower()}_{last_name.lower()}",
        ]
        
        # Weight toward professional patterns
        weights = [0.4, 0.2, 0.1, 0.15, 0.1, 0.05]
        pattern = random.choices(patterns, weights=weights)[0]
        
        # Add number suffix for potential duplicates (handled elsewhere)
        return f"{pattern}@{domain}"


# Singleton instance
_name_scraper: Optional[CensusNameScraper] = None


def get_name_generator(cache_dir: Optional[Path] = None) -> CensusNameScraper:
    """Get or create the name generator singleton."""
    global _name_scraper
    if _name_scraper is None:
        _name_scraper = CensusNameScraper(cache_dir)
    return _name_scraper
