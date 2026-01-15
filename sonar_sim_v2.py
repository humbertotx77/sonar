# packages/sonar-modern/sonar_modern.py
"""
Modern SONAR Detection System
Simple, clean implementation of underwater object detection
"""

from dataclasses import dataclass
from enum import Enum
from typing import List
import random
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

class ContactType(Enum):
    UNKNOWN = "Unknown"
    ROCK_STRUCTURE = "Rock/Structure" 
    VESSEL = "Vessel"
    MARINE_LIFE = "Marine Life"

@dataclass
class Contact:
    distance: float    # meters
    size: float        # meters  
    bearing: float     # degrees
    confidence: float  # 0.0 to 1.0
    contact_type: ContactType
    
    def __str__(self):
        return (f"{self.contact_type.value}: {self.distance:.1f}m at {self.bearing:.1f}° "
                f"(size: {self.size:.1f}m, conf: {self.confidence:.1%})")

class SonarSystem:
    """
    Modern SONAR detection system
    """
    
    def __init__(self, noise_threshold: float = 15.0, min_contact_size: int = 3):
        self.noise_threshold = noise_threshold
        self.min_contact_size = min_contact_size
        self.max_confidence = 0.0

    def analyze(self, ping_data: List[float], bearing_angles: List[float]) -> List[Contact]:
        """
        Analyze SONAR data and return detected contacts
        """
        if len(ping_data) != len(bearing_angles):
            raise ValueError("Data and bearing angles must have same length")
        
        logger.info(f"Analyzing {len(ping_data)} data points...")
        
        filtered_data = self._filter_noise(ping_data)
        contacts = self._find_contacts(filtered_data, bearing_angles)
        
        logger.info(f"Detected {len(contacts)} contacts")
        return contacts

    def _filter_noise(self, data: List[float]) -> List[float]:
        """Simple noise filtering using moving average"""
        filtered = []
        for i in range(len(data)):
            if i == 0 or i == len(data) - 1:
                filtered.append(data[i])
            else:
                # 3-point moving average
                avg = (data[i-1] + data[i] + data[i+1]) / 3.0
                filtered.append(avg)
        return filtered

    def _find_contacts(self, data: List[float], angles: List[float]) -> List[Contact]:
        """Find and classify contacts in the data"""
        contacts = []
        i = 0
        
        while i < len(data):
            if data[i] > self.noise_threshold:
                start_idx = i
                peak_strength = 0
                peak_idx = i
                
                # Find the end of this contact
                while i < len(data) and data[i] > self.noise_threshold:
                    if data[i] > peak_strength:
                        peak_strength = data[i]
                        peak_idx = i
                    i += 1
                
                end_idx = i - 1
                width = end_idx - start_idx + 1
                
                if width >= self.min_contact_size:
                    contact = self._create_contact(peak_strength, width, angles[peak_idx])
                    contacts.append(contact)
                    
                    if contact.confidence > self.max_confidence:
                        self.max_confidence = contact.confidence
            else:
                i += 1
                
        return contacts

    def _create_contact(self, strength: float, width: int, bearing: float) -> Contact:
        """Create a contact from signal characteristics"""
        # Calculate properties
        distance = max(0.0, (100.0 - strength) * 10.0)  # Stronger = closer
        confidence = min(strength / 100.0, 1.0)
        contact_type = self._classify_contact(strength, width)
        
        return Contact(
            distance=distance,
            size=width * 2.0,
            bearing=bearing,
            confidence=confidence,
            contact_type=contact_type
        )

    def _classify_contact(self, strength: float, width: int) -> ContactType:
        """Classify contact based on signal patterns"""
        if strength > 80.0:
            return ContactType.ROCK_STRUCTURE
        elif width > 10:
            return ContactType.VESSEL  
        elif strength < 40.0 and width < 5:
            return ContactType.MARINE_LIFE
        else:
            return ContactType.UNKNOWN

def generate_test_data(data_points: int = 360, num_contacts: int = 5) -> tuple:
    """Generate simulated SONAR data for testing"""
    random.seed(42)  # Consistent results
    
    # Background noise
    data = [5.0 + random.randint(0, 5) for _ in range(data_points)]
    angles = [i * (360.0 / data_points) for i in range(data_points)]
    
    # Add simulated contacts
    for _ in range(min(num_contacts, 10)):
        center = random.randint(0, data_points - 1)
        width = 3 + random.randint(0, 7)
        strength = 40.0 + random.randint(0, 59)
        
        # Create bell curve
        for j in range(-width // 2, width // 2 + 1):
            idx = (center + j) % data_points
            falloff = 1.0 - (j * j) / (width * width)
            data[idx] = max(data[idx], strength * falloff)
            
    return data, angles

def main():
    """Demo the SONAR system"""
    try:
        # Setup
        sonar = SonarSystem()
        data, angles = generate_test_data(num_contacts=5)
        
        # Analyze
        contacts = sonar.analyze(data, angles)
        
        # Results
        print(f"\n=== SONAR DETECTION RESULTS ===")
        print(f"Contacts found: {len(contacts)}")
        print(f"Highest confidence: {sonar.max_confidence:.1%}\n")
        
        for i, contact in enumerate(contacts, 1):
            print(f"{i}. {contact}")
            
    except Exception as e:
        logger.error(f"Error: {e}")
        raise

if __name__ == "__main__":
    main()