"""
Scene Visual Planner & Semantic Entity Resolver.
Authoritative intelligence layer transforming Reel narration into structured,
scene-specific visual briefs and AI image prompts:

1. Strict Scene-Level Context Isolation: The overall Reel topic provides background
   context but NEVER overrides a scene's own specific narrative subject.
2. Word-Boundary Semantic Matching: Tokenized matching preventing substring false
   positives (e.g. 'moti' in 'emotional', 'fire' in 'clarifier').
3. Disambiguation of Generic Stop-Words: Words like 'fire', 'house', 'love', 'wealth',
   'peace', 'remedy' do not automatically trigger unrelated planetary or ritual entities.
4. Devanagari Hindi & Sanskrit Normalization: Robust alias recognition across Hindi,
   Sanskrit, and English astrological and scientific terms.
5. Structured Visual Briefs: Detailed, validated specifications including subject,
   action, environment, lighting, composition, color palette, exclusions, and prompts.
6. Topic Contamination Prevention: Topic entities are strictly barred from appearing
   in scenes whose own narration describes a different subject.
7. Validation & Automatic Repair: Rejects or repairs generic, empty, or contradictory briefs.
"""

from __future__ import annotations

import copy
import logging
import re
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple

logger = logging.getLogger("SceneVisualPlanner")


class SceneValidationError(Exception):
    """Raised when a scene visual plan fails structural or semantic validation."""
    pass


@dataclass
class SceneVisualPlan:
    """Structured, authoritative visual specification for a single scene."""
    scene_id: str = "scene_1"
    scene_idx: int = 0
    exact_narration: str = ""
    core_meaning: str = ""
    main_subject: str = "cinematic scene subject"
    subject_action: str = "engaging in intentional cinematic action"
    environment: str = "atmospheric cinematic setting"
    time_of_day: str = "morning golden hour"
    mood: str = "contemplative, cinematic"
    composition: str = "9:16 vertical portrait composition"
    camera_framing: str = "35mm prime lens, shallow depth of field"
    lighting: str = "warm golden hour lighting"
    color_palette: str = "warm gold, deep amber, dark charcoal"
    visual_style: str = "cinematic photorealistic 35mm film photograph, 9:16 vertical"
    required_visual_elements: List[str] = field(default_factory=list)
    forbidden_visual_elements: List[str] = field(default_factory=list)
    continuity_requirements: str = "consistent warm cinematic 35mm tone"
    aspect_ratio: str = "9:16"
    generation_prompt: str = ""
    validation_criteria: List[str] = field(default_factory=list)
    entity_key: str = "custom"
    estimated_duration: float = 4.0
    is_valid: bool = True
    validation_errors: List[str] = field(default_factory=list)
    # Emotion-aware intelligence fields (Requirement 2)
    emotion: str = ""
    emotion_intensity: float = 0.8
    viewer_feeling: str = ""
    visual_concept: str = ""
    visual_metaphor: str = ""
    camera_angle: str = ""
    continuity_notes: str = ""
    image_prompt: str = ""
    # Script-first & semantic fallback intelligence fields
    visual_intent: str = ""
    required_entities: List[str] = field(default_factory=list)
    primary_visual_strategy: str = ""
    fallback_visual_strategy: str = ""
    fallback_generation_prompt: str = ""
    used_fingerprints: List[str] = field(default_factory=list)
    validation_passed: bool = False
    # 15 Structured Scene-Driven Visual Instructions (Production Architecture)
    visual_type: str = "procedural_3d"
    object_3d_type: Optional[str] = None
    _primary_subject: str = ""
    secondary_subjects: List[str] = field(default_factory=list)
    niche: str = "generic"
    scene_description: str = ""
    camera_motion: str = "orbit_clockwise"
    object_motion: str = "axial_rotation"
    particle_effects: str = "stardust_nebula"
    duration: float = 4.0
    transition: str = "fade"
    asset_requirements: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        # Authoritative Requirement 2 schema
        d["scene_id"] = self.scene_idx + 1 if isinstance(self.scene_idx, int) else 1
        d["narration"] = self.exact_narration
        d["core_meaning"] = self.core_meaning
        # 15 Structured Visual Instructions
        d["visual_type"] = self.visual_type
        d["object_3d_type"] = self.object_3d_type
        d["primary_subject"] = self.primary_subject
        d["secondary_subjects"] = self.secondary_subjects
        d["niche"] = self.niche
        d["scene_description"] = self.scene_description or self.visual_concept or self.core_meaning
        d["environment"] = self.environment
        d["camera_motion"] = self.camera_motion
        d["object_motion"] = self.object_motion
        d["lighting"] = self.lighting
        d["particle_effects"] = self.particle_effects
        d["color_palette"] = self.color_palette
        d["mood"] = self.mood
        d["duration"] = self.duration or self.estimated_duration
        d["transition"] = self.transition
        d["asset_requirements"] = self.asset_requirements
        d["emotion"] = self.emotion or self.mood
        d["emotion_intensity"] = self.emotion_intensity
        d["viewer_feeling"] = self.viewer_feeling
        d["visual_concept"] = self.visual_concept or self.core_meaning
        d["visual_metaphor"] = self.visual_metaphor
        d["subject"] = self.main_subject
        d["action"] = self.subject_action
        d["composition"] = self.composition
        d["camera_angle"] = self.camera_angle or self.camera_framing
        d["continuity_notes"] = self.continuity_notes or self.continuity_requirements
        d["image_prompt"] = self.image_prompt or self.generation_prompt
        # Script-first & semantic fallback metadata
        d["visual_intent"] = self.visual_intent
        d["required_entities"] = self.required_entities
        d["primary_visual_strategy"] = self.primary_visual_strategy
        d["fallback_visual_strategy"] = self.fallback_visual_strategy
        d["fallback_generation_prompt"] = self.fallback_generation_prompt
        d["used_fingerprints"] = self.used_fingerprints
        d["validation_passed"] = self.validation_passed
        # Backward compatibility aliases
        d["main_subject"] = self.main_subject
        d["subject_action"] = self.subject_action
        d["generation_prompt"] = self.image_prompt or self.generation_prompt
        return d

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> SceneVisualPlan:
        """Safely deserialize a dictionary into SceneVisualPlan preserving all fields."""
        return cls(
            scene_id=data.get("scene_id", "scene_1"),
            scene_idx=data.get("scene_idx", 0),
            exact_narration=data.get("narration") or data.get("exact_narration", ""),
            core_meaning=data.get("core_meaning", ""),
            main_subject=data.get("subject") or data.get("main_subject", ""),
            subject_action=data.get("action") or data.get("subject_action", ""),
            environment=data.get("environment", ""),
            time_of_day=data.get("time_of_day", "morning golden hour"),
            mood=data.get("mood", "contemplative, cinematic"),
            composition=data.get("composition", "centered hero composition"),
            camera_framing=data.get("camera_angle") or data.get("camera_framing", "50mm prime lens"),
            lighting=data.get("lighting", "warm golden light"),
            color_palette=data.get("color_palette", "warm gold, deep amber"),
            visual_style=data.get("visual_style", "cinematic photorealistic 9:16"),
            required_visual_elements=data.get("required_visual_elements", []),
            forbidden_visual_elements=data.get("forbidden_visual_elements", []),
            continuity_requirements=data.get("continuity_notes") or data.get("continuity_requirements", ""),
            aspect_ratio=data.get("aspect_ratio", "9:16"),
            generation_prompt=data.get("generation_prompt") or data.get("image_prompt", ""),
            validation_criteria=data.get("validation_criteria", []),
            entity_key=data.get("entity_key", "generic"),
            estimated_duration=float(data.get("duration") or data.get("estimated_duration", 4.0)),
            emotion=data.get("emotion", "awe"),
            emotion_intensity=data.get("emotion_intensity", "high"),
            viewer_feeling=data.get("viewer_feeling", "fascinated"),
            visual_concept=data.get("visual_concept", ""),
            visual_metaphor=data.get("visual_metaphor", ""),
            camera_angle=data.get("camera_angle", "50mm natural lens"),
            continuity_notes=data.get("continuity_notes", ""),
            image_prompt=data.get("image_prompt", ""),
            visual_intent=data.get("visual_intent", ""),
            required_entities=data.get("required_entities", []),
            primary_visual_strategy=data.get("primary_visual_strategy", ""),
            fallback_visual_strategy=data.get("fallback_visual_strategy", ""),
            fallback_generation_prompt=data.get("fallback_generation_prompt", ""),
            used_fingerprints=data.get("used_fingerprints", []),
            validation_passed=data.get("validation_passed", False),
            is_valid=data.get("is_valid", True),
            visual_type=data.get("visual_type", "procedural_3d"),
            object_3d_type=data.get("object_3d_type"),
            _primary_subject=data.get("primary_subject", ""),
            secondary_subjects=data.get("secondary_subjects", []),
            niche=data.get("niche", "generic"),
            scene_description=data.get("scene_description", ""),
            camera_motion=data.get("camera_motion", "orbit_clockwise"),
            object_motion=data.get("object_motion", "axial_rotation"),
            particle_effects=data.get("particle_effects", "stardust_nebula"),
            duration=float(data.get("duration", 4.0)),
            transition=data.get("transition", "fade"),
            asset_requirements=data.get("asset_requirements", {}),
        )

    @property
    def narration(self) -> str:
        return self.exact_narration

    @property
    def subject(self) -> str:
        return self.main_subject

    @property
    def primary_subject(self) -> str:
        return self._primary_subject or self.main_subject

    @primary_subject.setter
    def primary_subject(self, val: str):
        self._primary_subject = val

    @property
    def action(self) -> str:
        return self.subject_action


class SceneVisualPlanner:
    """
    Analyzes scene-specific script content to build dedicated, unambiguous visual plans.
    Guarantees:
    - Exactly one coherent visual concept per scene.
    - Zero topic contamination across unrelated scenes.
    - Zero procedural 3D geometric wireframes or ring drawings.
    - Zero uncurated or unrelated fallbacks.
    """

    # Concrete Entity Definitions with Strict Token Boundaries
    SPECIFIC_ENTITIES: Dict[str, Dict[str, Any]] = {
        # Scientific & Biological Entities
        "nervous_system": {
            "name": "human central nervous system and brain neural synapses",
            "keywords": [
                "nervous system", "तंत्रिका", "तंत्रिका तंत्र", "neuro", "neuroscience",
                "brain", "synapse", "synapses", "मस्तिष्क", "neurons", "neural", "bio-electric"
            ],
            "objects": ["human neural pathways", "glowing synaptic connections", "calm bio-electric pulses"],
            "exclusions": ["gemstone", "rudraksha bead", "temple", "horoscope chart", "fire", "taco", "insect", "rings", "beads"],
            "default_action": "radiating soothing calm bio-electric harmonic waves",
            "default_setting": "dark minimalist anatomical background with soft glowing cyan and amber neural light",
            "time_of_day": "timeless dark void",
            "mood": "introspective, scientific, calm",
            "composition": "macro close-up shot of glowing synaptic dendrites",
            "camera_framing": "shallow depth of field, 100mm macro lens focus",
            "lighting": "soft bioluminescent cyan and warm amber glow against deep obsidian",
            "color_palette": "deep obsidian, electric cyan, warm golden amber",
        },
        "heart_cardiovascular": {
            "name": "human heart and soothing rhythmic cardiovascular pulse",
            "keywords": ["heart", "हृदय", "रक्तचाप", "blood pressure", "cardiovascular", "pulse rate", "धड़कन"],
            "objects": ["anatomical heart silhouette", "soothing rhythmic pulse wave", "vascular warmth"],
            "exclusions": ["food", "insect", "gemstone", "spacecraft", "rudraksha"],
            "default_action": "pulsing steadily with calming warm vital energy",
            "default_setting": "serene anatomical dark aesthetic with soft amber glow",
            "time_of_day": "timeless dark void",
            "mood": "peaceful, biological, vital",
            "composition": "medium close-up of vital energetic heart center",
            "camera_framing": "centered framing with soft ethereal edge falloff",
            "lighting": "subtle crimson and warm terracotta backlighting",
            "color_palette": "terracotta, deep burgundy, warm gold",
        },
        "meditation_zen": {
            "name": "person meditating in deep peaceful mindfulness",
            "keywords": [
                "meditat", "ध्यान", "एकांत", "zen", "mindfulness", "peace of mind",
                "mental peace", "मन की शांति", "deep peace", "प्राणायाम", "साधना"
            ],
            "objects": ["meditator seated in padmasana", "soft morning sun rays", "calm serene posture"],
            "exclusions": ["violent fire", "luxury jewelry", "office desk", "food", "insect", "crowd"],
            "default_action": "breathing mindfully with closed eyes in complete stillness",
            "default_setting": "peaceful dawn sanctuary overlooking quiet misty mountains",
            "time_of_day": "early dawn golden hour",
            "mood": "tranquil, transcendent, serene",
            "composition": "medium profile portrait with sweeping scenic background",
            "camera_framing": "rule-of-thirds, 50mm natural eye-level framing",
            "lighting": "diffused warm golden sunrise rays filtering through mist",
            "color_palette": "soft dawn gold, misty slate blue, warm earth tones",
        },
        "astrology_consultation": {
            "name": "professional Vedic astrologer conducting birth chart consultation",
            "keywords": [
                "consultation", "परामर्श", "case study", "client", "जातक", "क्लाइंट",
                "सत्र", "विश्लेषण", "chart analysis", "1-on-1", "परामर्श सत्र"
            ],
            "objects": ["aged parchment Vedic Kundli birth chart", "brass astrolabe", "magnifying glass", "ancient Sanskrit scrolls"],
            "exclusions": ["rough gemstones", "satellite probe", "food", "taco", "insect", "rudraksha"],
            "default_action": "carefully examining birth chart planetary houses with traditional brass compass",
            "default_setting": "scholarly study desk lit by warm flickering brass oil lamp with ancient Sanskrit texts",
            "time_of_day": "evening twilight",
            "mood": "scholarly, wise, reverent",
            "composition": "over-the-shoulder medium shot focusing on parchment chart",
            "camera_framing": "35mm vintage lens, cinematic shallow depth of field",
            "lighting": "warm directional candlelight and flickering brass oil lamp glow",
            "color_palette": "rich sepia, antique brass gold, dark mahogany",
        },
        # Specific Sacred Vedic Gemstones (Strict Precedence)
        "emerald_gemstone": {
            "name": "certified natural vivid green Zambian Emerald gemstone",
            "keywords": [
                "emerald", "panna", "पन्ना", "green emerald", "जाम्बियन पन्ना",
                "मरकत", "mercury gemstone"
            ],
            "objects": [
                "natural cut vivid green emerald gemstone",
                "crystalline facets glowing with brilliant emerald luster",
                "velvet gemologist pedestal"
            ],
            "exclusions": [
                "generic horoscope chart", "kundli chart alone", "temple", "havan",
                "fire", "saturn", "rudraksha", "unrelated gemstones"
            ],
            "default_action": "glowing with intense natural crystalline green brilliance",
            "default_setting": "luxurious dark obsidian display pedestal with subtle studio rim lighting",
            "time_of_day": "studio lighting",
            "mood": "luxurious, crystalline, radiant",
            "composition": "extreme macro hero product shot of emerald gemstone facets",
            "camera_framing": "100mm macro lens, 1:1 ratio, razor sharp facet focus",
            "lighting": "focused directional diamond spotlight catching emerald crystal depth",
            "color_palette": "vivid emerald green, deep forest green, obsidian black, subtle gold",
        },
        "blue_sapphire_gemstone": {
            "name": "certified natural royal blue sapphire Neelam gemstone",
            "keywords": ["blue sapphire", "sapphire", "neelam", "नीलम", "saturn gemstone"],
            "objects": ["natural cut royal blue sapphire gemstone", "crystalline facets catching deep blue brilliance"],
            "exclusions": ["generic horoscope chart", "temple", "havan", "emerald"],
            "default_action": "radiating deep celestial royal blue luminescence",
            "default_setting": "dark velvet pedestal with dramatic side lighting",
            "time_of_day": "studio lighting",
            "mood": "regal, powerful, celestial",
            "composition": "extreme macro product shot of sapphire facets",
            "camera_framing": "macro focus on crystalline crown facets",
            "lighting": "sharp directional white rim light on blue crystal",
            "color_palette": "royal blue, cobalt, midnight navy, silver",
        },
        "yellow_sapphire_gemstone": {
            "name": "certified natural golden yellow sapphire Pukhraj gemstone",
            "keywords": ["yellow sapphire", "pukhraj", "पुखराज", "jupiter gemstone"],
            "objects": ["natural cut golden yellow sapphire gemstone", "crystalline facets glowing with warm amber-gold light"],
            "exclusions": ["generic horoscope chart", "temple", "havan", "emerald"],
            "default_action": "glowing with warm honey-yellow crystalline warmth",
            "default_setting": "warm dark marble pedestal",
            "time_of_day": "studio lighting",
            "mood": "auspicious, warm, radiant",
            "composition": "macro close-up of golden gemstone",
            "camera_framing": "macro prime lens focus",
            "lighting": "warm directional golden key light",
            "color_palette": "canary yellow, warm amber, honey gold",
        },
        "ruby_gemstone": {
            "name": "certified natural pigeon blood red Ruby Manik gemstone",
            "keywords": ["ruby", "manik", "माणिक", "माणिक्य", "sun gemstone"],
            "objects": ["natural cut deep red ruby gemstone", "crystalline facets glowing with radiant crimson luster"],
            "exclusions": ["generic horoscope chart", "temple", "havan", "emerald"],
            "default_action": "radiating passionate crimson red crystalline fire",
            "default_setting": "dark obsidian gemstone stage",
            "time_of_day": "studio lighting",
            "mood": "regal, passionate, solar",
            "composition": "extreme macro hero shot of ruby facets",
            "camera_framing": "macro 1:1 focus",
            "lighting": "high-contrast dramatic rim light catching ruby fire",
            "color_palette": "pigeon blood red, crimson, deep scarlet, obsidian",
        },
        "kundli_chart": {
            "name": "ancient authentic Vedic astrological Kundli birth chart",
            "keywords": [
                "kundli", "कुंडली", "birth chart", "जन्मपत्रिका", "horoscope chart",
                "astrology chart", "natal chart", "जन्म कुंडली"
            ],
            "objects": ["traditional diamond-grid Kundli chart on aged parchment", "handwritten Sanskrit planetary symbols"],
            "exclusions": ["modern computer screen", "unrelated gemstones", "food", "insects", "modern gadgets"],
            "default_action": "softly illuminated by warm candlelight revealing intricate planetary houses",
            "default_setting": "dark antique wooden table beside aged Sanskrit astrological scrolls",
            "time_of_day": "night study hours",
            "mood": "mystical, profound, ancient",
            "composition": "overhead flat-lay with subtle 15-degree tilt",
            "camera_framing": "macro focus on central lagna diamond grid",
            "lighting": "low-key warm golden side-light raking across aged parchment paper texture",
            "color_palette": "parchment cream, burnt umber, antique gold, deep charcoal",
        },
        "copper_water_remedy": {
            "name": "traditional pure hammered copper water vessel",
            "keywords": ["copper", "tamba", "तांबे", "copper vessel", "copper pot", "तांबे का लोटा", "water remedy", "ताम्र"],
            "objects": ["hand-hammered pure copper water pot", "fresh pure water", "sacred green tulsi basil leaf"],
            "exclusions": ["saturn planet", "gemstone rings", "fire altar", "food", "insect", "rudraksha"],
            "default_action": "holding crystal-clear water catching morning sunlight",
            "default_setting": "clean peaceful prayer altar with morning golden sunbeams",
            "time_of_day": "early morning sunrise",
            "mood": "pure, healing, fresh",
            "composition": "centered still-life hero shot",
            "camera_framing": "85mm prime lens with soft blurred prayer background",
            "lighting": "radiant morning sunbeam creating specular highlight on copper rim",
            "color_palette": "bright metallic copper, clear water reflections, vivid tulsi green",
        },
        "rudraksha_bead": {
            "name": "authentic sacred natural Nepali Rudraksha bead",
            "keywords": ["rudraksha", "rudraksh", "रुद्राक्ष", "mukhi", "पंचमुखी", "पांच मुखी", "5 mukhi", "mala bead"],
            "objects": ["natural Nepali rudraksha bead with distinct carved mukhi grooves", "fine organic woody texture"],
            "exclusions": ["cut crystal", "plastic", "food", "insects", "modern gadgets", "synthetic 3D models"],
            "default_action": "resting majestically with pure sacred water droplets",
            "default_setting": "rich dark textured stone altar with warm ambient temple glow",
            "time_of_day": "morning puja hour",
            "mood": "sacred, divine, grounded",
            "composition": "macro close-up revealing organic mukhi contours",
            "camera_framing": "extreme close-up macro with 1:1 reproduction ratio",
            "lighting": "warm directional morning temple light with soft shadows",
            "color_palette": "rich walnut brown, warm terracotta, dark granite gray",
        },
        "pyrite_crystal": {
            "name": "natural raw golden Pyrite crystal cluster",
            "keywords": ["pyrite", "पायराइट", "fool's gold", "iron pyrite"],
            "objects": ["raw cubic pyrite crystal clusters", "metallic brass-gold luster facets"],
            "exclusions": ["cut diamond", "rudraksha", "planets", "food", "synthetic rings"],
            "default_action": "sparkling with warm reflective metallic golden luster",
            "default_setting": "dark slate stone pedestal with focused dramatic studio lighting",
            "time_of_day": "studio controlled lighting",
            "mood": "luxurious, powerful, grounded",
            "composition": "hero product macro shot showcasing natural cubic geometry",
            "camera_framing": "macro focus on reflective cubic cleavage planes",
            "lighting": "dramatic dual rim-lighting highlighting metallic gold edges",
            "color_palette": "metallic brass gold, charcoal slate, warm bronze",
        },
        "amethyst_crystal": {
            "name": "natural raw purple Amethyst crystal geode",
            "keywords": ["amethyst", "कटेला", "जामुनिया"],
            "objects": ["deep violet crystalline quartz points", "raw natural geode rim"],
            "exclusions": ["yellow crystals", "planets", "rudraksha"],
            "default_action": "radiating rich purple crystalline highlights",
            "default_setting": "dark velvet surface with soft celestial backlighting",
            "time_of_day": "twilight",
            "mood": "spiritual, calming, intuitive",
            "composition": "close-up angle emphasizing internal crystal cavern",
            "camera_framing": "medium macro with rich depth of field",
            "lighting": "soft diffused violet and cool white edge illumination",
            "color_palette": "royal purple, violet, soft lavender, dark onyx",
        },
        "black_tourmaline": {
            "name": "natural raw Black Tourmaline crystal tower",
            "keywords": ["tourmaline", "टूमलाइन", "black tourmaline"],
            "objects": ["jet-black striated tourmaline crystal", "protective columnar formation"],
            "exclusions": ["colorful gems", "planets", "rudraksha"],
            "default_action": "standing tall and impenetrable catching delicate rim light",
            "default_setting": "dark grounding surface with subtle defensive aura flare",
            "time_of_day": "low-key dusk",
            "mood": "protective, impenetrable, grounded",
            "composition": "vertical hero shot emphasizing columnar striations",
            "camera_framing": "eye-level vertical 9:16 composition",
            "lighting": "single high-contrast rim light revealing fine surface striations",
            "color_palette": "jet black, dark charcoal, subtle cool silver rim",
        },
        "citrine_crystal": {
            "name": "natural warm golden Citrine crystal",
            "keywords": ["citrine", "सिट्रीन"],
            "objects": ["warm amber-yellow quartz cluster", "sunlit crystalline facets"],
            "exclusions": ["purple crystals", "planets", "rudraksha"],
            "default_action": "glowing with warm golden sunshine energy",
            "default_setting": "refined wooden desk in morning golden hour light",
            "time_of_day": "morning golden hour",
            "mood": "abundant, joyous, radiant",
            "composition": "close-up hero framing on amber crystal points",
            "camera_framing": "shallow depth of field, warm morning bokeh",
            "lighting": "backlit morning sunbeams passing through translucent crystal",
            "color_palette": "warm amber, honey gold, soft sunlit cream",
        },
        "planet_saturn": {
            "name": "planet Saturn with majestic rings in deep cosmic space",
            "keywords": ["saturn", "shani", "शनि", "shani dev", "शनिदेव", "sade sati", "साढ़ेसाती"],
            "objects": ["planet Saturn", "detailed icy ring system", "starry cosmos"],
            "exclusions": ["gemstone jewelry", "earth landscapes", "food", "insects", "rudraksha"],
            "default_action": "looming majestically in quiet deep cosmic orbit",
            "default_setting": "vast dark cosmos with distant twinkling stars and subtle nebular dust",
            "time_of_day": "deep cosmic space",
            "mood": "austere, majestic, karmic, eternal",
            "composition": "wide cinematic cosmic composition with diagonal ring angle",
            "camera_framing": "wide-angle astronomical space photography perspective",
            "lighting": "distant pale sunlight grazing the curvature of the planet and rings",
            "color_palette": "pale ochre, deep cosmic black, icy silver rings, deep navy",
        },
        "planet_jupiter": {
            "name": "giant banded planet Jupiter in dark cosmic space",
            "keywords": ["jupiter", "brihaspati", "guru", "बृहस्पति", "गुरु ग्रह", "गुरुदेव"],
            "objects": ["banded atmosphere of Jupiter", "Great Red Spot", "swirling cloud bands"],
            "exclusions": ["rings of saturn", "gemstones", "food", "rudraksha"],
            "default_action": "spinning gracefully in silent space radiating golden majesty",
            "default_setting": "deep starfield with gentle golden cosmic glow",
            "time_of_day": "deep cosmic space",
            "mood": "benevolent, vast, expansive, divine",
            "composition": "grand planetary portrait filling lower two-thirds of frame",
            "camera_framing": "telephoto deep space perspective",
            "lighting": "warm cosmic solar radiance illuminating planetary cloud bands",
            "color_palette": "warm ochre, swirling ivory, terracotta orange, deep cosmic void",
        },
        "planet_mars": {
            "name": "red planet Mars with cratered terrain in dark space",
            "keywords": ["mars", "mangal", "मंगल", "मंगल ग्रह", "भौम"],
            "objects": ["reddish cratered planet Mars", "dust storms", "rusty red planetary surface"],
            "exclusions": ["green terrain", "saturn rings", "food", "rudraksha"],
            "default_action": "radiating fiery reddish cosmic presence in orbit",
            "default_setting": "deep starry space with crimson cosmic aura",
            "time_of_day": "deep cosmic space",
            "mood": "courageous, intense, powerful",
            "composition": "dramatic off-center spherical framing",
            "camera_framing": "cinematic telephoto orbital perspective",
            "lighting": "harsh directional solar illumination creating stark crater shadows",
            "color_palette": "crimson red, rusty orange, burnt sienna, deep space black",
        },
        "planet_moon": {
            "name": "luminous Full Moon in dark starry midnight sky",
            "keywords": ["moon", "chandra", "चंद्रमा", "चन्द्र", "पूर्णिमा", "full moon", "lunar"],
            "objects": ["detailed cratered surface of the moon", "silvery lunar glow", "wispy clouds"],
            "exclusions": ["daytime sky", "sun flares", "food", "rudraksha"],
            "default_action": "casting silvery peaceful lunar light through thin midnight clouds",
            "default_setting": "deep midnight blue starfield with serene cosmic dust",
            "time_of_day": "midnight",
            "mood": "peaceful, serene, contemplative, intuitive",
            "composition": "upper-third lunar placement with delicate cloud trails below",
            "camera_framing": "200mm telephoto astronomical night photograph",
            "lighting": "pure silvery lunar glow illuminating atmospheric haze",
            "color_palette": "lunar silver, midnight blue, ethereal soft white",
        },
        "planet_sun": {
            "name": "radiant solar Sun with blazing corona flares in space",
            "keywords": ["sun", "surya", "सूर्य", "सूर्यदेव", "आदित्य", "solar flare"],
            "objects": ["blazing golden sun", "photosphere texture", "glowing solar prominences"],
            "exclusions": ["dark night", "moon", "gemstones", "rudraksha"],
            "default_action": "emitting brilliant warm golden solar energy and light rays",
            "default_setting": "space canvas with golden corona radiance against deep void",
            "time_of_day": "eternal solar radiance",
            "mood": "vital, sovereign, empowering",
            "composition": "central dramatic solar sphere with sweeping corona flares",
            "camera_framing": "filtered solar telescope view with corona prominence",
            "lighting": "intense golden-white core with radiant warm amber corona",
            "color_palette": "brilliant gold, warm saffron, incandescent white, deep space void",
        },
        "sacred_yantra": {
            "name": "sacred geometric Vedic Yantra etched on polished brass plate",
            "keywords": ["yantra", "यंत्र", "sri yantra", "श्री यंत्र", "sacred geometry", "ज्यामिति"],
            "objects": ["interlocking triangles of Sri Yantra", "fine engraved sacred Sanskrit geometric lines"],
            "exclusions": ["food", "insects", "rough stones", "rudraksha"],
            "default_action": "reflecting warm amber light from ceremonial flame",
            "default_setting": "sacred temple altar surrounded by fresh red lotus petals",
            "time_of_day": "evening puja hour",
            "mood": "sacred, precise, meditative, divine",
            "composition": "direct overhead top-down geometric symmetry shot",
            "camera_framing": "50mm overhead macro focusing on central bindu point",
            "lighting": "warm directional candlelight creating subtle specular reflections along etched lines",
            "color_palette": "polished brass gold, deep lotus red, dark sandalwood brown",
        },
        "sacred_temple_lamps": {
            "name": "sacred glowing brass oil lamps in ancient temple sanctum",
            "keywords": [
                "temple", "sanctum", "मंदिर", "दीपक", "diyas", "oil lamp",
                "deepam", "दीप", "आरती", "altar", "sanctum sanctorum"
            ],
            "objects": ["ornate traditional brass oil lamps (diyas)", "warm flickering golden flames"],
            "exclusions": ["modern electric lights", "food", "insects", "spacecraft", "rudraksha"],
            "default_action": "flickering with warm divine light casting golden reflections on carved stone pillars",
            "default_setting": "ancient granite Hindu temple sanctum sanctorum in twilight",
            "time_of_day": "evening twilight",
            "mood": "sacred, devotional, warm, reverent",
            "composition": "warm atmospheric medium shot with multiple lamps creating bokeh",
            "camera_framing": "shallow depth of field, 35mm cinematic lens",
            "lighting": "warm organic flame-light illuminating ancient carved stone textures",
            "color_palette": "warm flame gold, glowing amber, dark temple granite gray",
        },
        "sacred_havan_altar": {
            "name": "sacred Vedic Havan fire altar with pure consecrated flames",
            "keywords": [
                "havan", "हवन", "yagya", "यज्ञ", "homa", "fire altar",
                "sacred fire", "अग्नि कुंड", "हवन कुंड", "अग्नि"
            ],
            "objects": ["copper or brick havan kund", "pure glowing ceremonial orange flames", "sacred samagri"],
            "exclusions": ["wild forest fire", "trash fire", "food", "insects", "rudraksha"],
            "default_action": "burning cleanly with rising fragrant smoke and glowing embers",
            "default_setting": "peaceful ceremonial courtyard with sacred Vedic geometric chalk rangoli",
            "time_of_day": "morning sacred ritual hour",
            "mood": "purifying, sacred, consecrated, intense",
            "composition": "ground-level medium angle focusing on clean sacred flames",
            "camera_framing": "50mm prime lens with soft smoke trails drifting upwards",
            "lighting": "vibrant natural flame illumination with warm glowing embers",
            "color_palette": "blazing saffron orange, glowing ember red, antique copper",
        },
        "executive_desk_focus": {
            "name": "clean executive office desk with professional focus",
            "keywords": [
                "career", "office", "work desk", "business", "कार्यस्थल",
                "करियर", "व्यापार", "नौकरी", "desk", "workplace", "leadership"
            ],
            "objects": ["clean wooden executive desk", "fine fountain pen", "leather-bound notebook with notes"],
            "exclusions": ["chaos", "mess", "food", "insects", "rudraksha", "planets"],
            "default_action": "illuminated by warm morning window sunlight signifying clarity and productivity",
            "default_setting": "quiet modern professional office space with soft ambient bokeh",
            "time_of_day": "morning 9 AM business hour",
            "mood": "focused, poised, professional, dignified",
            "composition": "elegant low-angle desk perspective",
            "camera_framing": "35mm architectural lens, clean rectilinear lines",
            "lighting": "diffused natural window morning light and warm task lamp",
            "color_palette": "warm oak wood, deep espresso leather, soft morning white",
        },
    }

    # Stop words that must NOT trigger entities on their own
    DISAMBIGUATION_STOP_WORDS: Set[str] = {
        "fire", "house", "houses", "love", "wealth", "money", "peace", "remedy",
        "remedies", "metal", "stone", "rules", "rule", "sign", "signs", "danger",
        "mistake", "truth", "secret", "reason", "ways", "life", "first", "second",
        "third", "point", "guide", "placement", "water", "chart", "energy",
    }

    @classmethod
    def matches_entity(cls, text: str, keywords: List[str]) -> bool:
        """
        Strict word-boundary matching for English and Devanagari Hindi.
        Prevents substring false positives (e.g. 'moti' in 'emotional').
        """
        if not text:
            return False
        for kw in keywords:
            # English word boundary
            if re.search(r"[a-zA-Z]", kw):
                pattern = rf"\b{re.escape(kw)}\b"
                if re.search(pattern, text, flags=re.IGNORECASE):
                    return True
            else:
                # Devanagari word boundary
                pattern = rf"(?<![\w\u0900-\u097F]){re.escape(kw)}(?![\w\u0900-\u097F])"
                if re.search(pattern, text):
                    return True
        return False

    @classmethod
    def detect_scene_entity(cls, text: str) -> Optional[Tuple[str, Dict[str, Any]]]:
        """
        Detects specific entity from text using strict token boundary matching.
        Priority: Specific physical subjects (gemstones, crystals, specific planets)
        take strict precedence over generic background mentions like 'kundli'.
        """
        if not text:
            return None
        text_lower = text.lower()

        # Priority 1: Specific Sacred Gemstones & Crystals (Strict Precedence)
        gemstone_keys = [
            "emerald_gemstone", "blue_sapphire_gemstone", "yellow_sapphire_gemstone",
            "ruby_gemstone", "pyrite_crystal", "amethyst_crystal", "black_tourmaline",
            "citrine_crystal", "rudraksha_bead", "copper_water_remedy"
        ]
        for key in gemstone_keys:
            if key in cls.SPECIFIC_ENTITIES and cls.matches_entity(text_lower, cls.SPECIFIC_ENTITIES[key]["keywords"]):
                return key, cls.SPECIFIC_ENTITIES[key]

        # Priority 2: Specific Celestial Bodies / Planets
        planet_keys = ["planet_saturn", "planet_jupiter", "planet_mars", "planet_moon", "planet_sun"]
        for key in planet_keys:
            if key in cls.SPECIFIC_ENTITIES and cls.matches_entity(text_lower, cls.SPECIFIC_ENTITIES[key]["keywords"]):
                return key, cls.SPECIFIC_ENTITIES[key]

        # Priority 3: Executive Desk / Career Focus
        if "executive_desk_focus" in cls.SPECIFIC_ENTITIES and cls.matches_entity(text_lower, cls.SPECIFIC_ENTITIES["executive_desk_focus"]["keywords"]):
            return "executive_desk_focus", cls.SPECIFIC_ENTITIES["executive_desk_focus"]

        # Priority 4: All other specific entities in definition order
        for key, entity_def in cls.SPECIFIC_ENTITIES.items():
            if cls.matches_entity(text_lower, entity_def["keywords"]):
                return key, entity_def
        return None

    @classmethod
    def resolve_semantic_strategies(cls, narration: str, topic: str = "", niche: str = "") -> Dict[str, Any]:
        """
        Determines semantic visual intent, required entities, primary visual strategy,
        and fallback visual strategy strictly driven by the narration text and niche.
        Guarantees:
        - Script narration is the sole source of truth.
        - Non-astrology niches NEVER receive astrological entities (Saturn, Kundli, havan, etc.).
        - Fallback visual is an alternative visual representing the same semantic meaning.
        """
        text = f"{narration} {topic}".lower()
        spoken = narration.lower()

        # Route non-astrology niches to clean niche-specific semantics
        norm_niche = (niche or "").lower().strip()
        if norm_niche and norm_niche not in ("astrology_spirituality", "astrology_vedic", "astrology"):
            if "tech" in norm_niche or "ai" in norm_niche:
                return {
                    "visual_intent": "technology_ai_architecture",
                    "required_entities": ["neural network visualizer", "high-speed optical data nodes"],
                    "primary_visual_strategy": "interactive glowing neural nodes and synthetic compute topologies",
                    "fallback_visual_strategy": "minimalist server chassis with pulsing fiber optic conduits in dark glass server room",
                    "fallback_generation_prompt": (
                        "cinematic photorealistic 9:16 vertical luxury photograph of modern high-performance AI data server racks with pulsing cobalt-blue fiber optic conduits, dark obsidian glass reflections, atmospheric tech depth, 35mm film grain, 8k resolution, no text, no watermark, no cgi cartoons, no planets"
                    ),
                }
            elif "finan" in norm_niche:
                return {
                    "visual_intent": "market_financial_growth",
                    "required_entities": ["candlestick market chart", "gold bullion vault"],
                    "primary_visual_strategy": "luminous multi-screen financial analytics terminal with real-time volatility graphs",
                    "fallback_visual_strategy": "stack of polished gold bullion bars resting beside minimalist market trend screens in dark luxury office",
                    "fallback_generation_prompt": (
                        "cinematic photorealistic 9:16 vertical luxury photograph of pristine 999.9 gold bullion bars on black granite desk reflecting ambient trading terminal graphs, dramatic directional lighting, 35mm film grain, 8k resolution, no text overlays, no watermarks, no cgi, no cartoons, no planets"
                    ),
                }
            elif "fit" in norm_niche:
                return {
                    "visual_intent": "athletic_performance_and_iron",
                    "required_entities": ["olympic iron barbell", "athletic silhouette"],
                    "primary_visual_strategy": "athletic figure gripping a chalked knurled steel barbell in atmospheric gym",
                    "fallback_visual_strategy": "heavy cast iron dumbbells on rubber gym flooring with chalk powder and dramatic rim lighting",
                    "fallback_generation_prompt": (
                        "cinematic photorealistic 9:16 vertical luxury photograph of textured heavy cast iron dumbbells with white chalk dust on dark gym floor, dramatic high-contrast golden rim light, 35mm film grain, 8k resolution, no text, no watermark, no cgi, no planets"
                    ),
                }
            elif "health" in norm_niche or "science" in norm_niche:
                if any(k in spoken for k in ["nervous system", "stress", "calm", "vitality", "swasthya"]):
                    return {
                        "visual_intent": "biological_vitality_and_calm",
                        "required_entities": ["neural synapse or serene vital calm"],
                        "primary_visual_strategy": "neural balance and bio-electric calm",
                        "fallback_visual_strategy": "tranquil serene forest with morning sunlight filtering through ancient cedar trees, radiating natural biological calm and vitality",
                        "fallback_generation_prompt": (
                            "cinematic photorealistic 9:16 vertical luxury photograph of a sun-drenched serene cedar forest canopy at sunrise, golden god rays filtering through pine needles, dew drops, peaceful revitalizing morning atmosphere, 35mm film grain, 8k resolution, no text overlays, no watermarks, no cgi, no cartoons"
                        ),
                    }
                return {
                    "visual_intent": "biomedical_cellular_discovery",
                    "required_entities": ["DNA double helix model", "optical scientific microscope"],
                    "primary_visual_strategy": "illuminated biomedical laboratory with precision glassware and molecular models",
                    "fallback_visual_strategy": "high-precision brass and chrome scientific microscope focusing on illuminated specimen in pristine research lab",
                    "fallback_generation_prompt": (
                        "cinematic photorealistic 9:16 vertical luxury photograph of precision laboratory microscope on clean stainless steel bench with glowing amber specimen slide, soft scientific bokeh, 35mm film grain, 8k resolution, no text, no watermark, no cgi, no planets"
                    ),
                }
            elif "psych" in norm_niche or "mind" in norm_niche:
                return {
                    "visual_intent": "mindset_cognitive_clarity",
                    "required_entities": ["contemplative executive silhouette", "minimalist obsidian sculpture"],
                    "primary_visual_strategy": "focused intellectual gazing out high-rise panoramic window in deep contemplation",
                    "fallback_visual_strategy": "minimalist balanced stone cairn on smooth teak wood desk under focused spotlight",
                    "fallback_generation_prompt": (
                        "cinematic photorealistic 9:16 vertical luxury photograph of a contemplative thinker in modern minimalist architectural study with floor-to-ceiling glass, soft diffused morning light, quiet intellectual composure, 35mm film grain, 8k resolution, no text, no watermark, no cgi, no planets"
                    ),
                }
            elif "edu" in norm_niche or "hist" in norm_niche:
                return {
                    "visual_intent": "historical_knowledge_archive",
                    "required_entities": ["leather-bound manuscript", "bronze artifact"],
                    "primary_visual_strategy": "ancient archival library with towering mahogany bookshelves and brass reading lamps",
                    "fallback_visual_strategy": "ancient leather-bound historical folio open on dark oak library desk under amber reading lamp",
                    "fallback_generation_prompt": (
                        "cinematic photorealistic 9:16 vertical luxury photograph of grand historic library with towering oak book stacks, dust motes dancing in warm sunbeam, open antique leather manuscript, 35mm film grain, 8k resolution, no text, no watermark, no cgi, no planets"
                    ),
                }
            elif "busin" in norm_niche or "entrep" in norm_niche:
                return {
                    "visual_intent": "executive_enterprise_growth",
                    "required_entities": ["corner office architectural view", "enterprise strategy blueprint"],
                    "primary_visual_strategy": "modern corporate boardroom with panoramic skyscraper skyline view at twilight",
                    "fallback_visual_strategy": "sleek architectural model and glass chess set on polished rosewood executive conference table",
                    "fallback_generation_prompt": (
                        "cinematic photorealistic 9:16 vertical luxury photograph of corner executive boardroom overlooking illuminated modern metropolis skyline at dusk, polished marble, quiet authority, 35mm film grain, 8k resolution, no text, no watermark, no cgi, no planets"
                    ),
                }
            elif "gam" in norm_niche or "entert" in norm_niche:
                return {
                    "visual_intent": "cyberpunk_interactive_gaming",
                    "required_entities": ["mechanical gaming keyboard", "dual-monitor workstation"],
                    "primary_visual_strategy": "high-performance esports battlestation with neon ambient illumination and reactive monitors",
                    "fallback_visual_strategy": "custom liquid-cooled gaming PC chassis with illuminated acrylic tubes and mechanical controller",
                    "fallback_generation_prompt": (
                        "cinematic photorealistic 9:16 vertical luxury photograph of modern gaming battlestation with ultraviolet and teal ambient LED backlighting, mechanical keyboard, dark brushed metal, 35mm film grain, 8k resolution, no text, no watermark, no cgi, no planets"
                    ),
                }
            else:
                return {
                    "visual_intent": "neutral_modern_cinematic",
                    "required_entities": ["modern minimalist interior", "sculptural architectural element"],
                    "primary_visual_strategy": "clean contemporary architectural scene with refined geometric harmony",
                    "fallback_visual_strategy": "minimalist marble pedestal with elegant kinetic pendulum under soft daylight",
                    "fallback_generation_prompt": (
                        "cinematic photorealistic 9:16 vertical luxury photograph of clean minimalist architectural space, natural limestone, soft diffused daylight, elegant calm composition, 35mm film grain, 8k resolution, no text, no watermark, no cgi, no planets"
                    ),
                }

        has_saturn = any(k in spoken for k in ["saturn", "shani", "शनि"])
        has_kundli = any(k in spoken for k in ["kundli", "kundali", "birth chart", "कुंडली", "chart", "horoscope"])

        # Check Category A: Career delays / workplace obstacles / professional struggle
        career_keywords = [
            "career", "job", "promotion", "work", "business", "delay", "delays",
            "obstacle", "obstacles", "struggle", "struggles", "profession", "office",
            "workplace", "patience", "perseverance", "कर्म", "करियर", "नौकरी", "व्यापार",
            "बाधा", "विलंब", "धीमा", "रुकावट", "मेहनत"
        ]
        if any(k in spoken for k in career_keywords) or (any(k in text for k in ["career", "profession"]) and any(k in spoken for k in ["delay", "obstacle", "slow", "struggle"])):
            return {
                "visual_intent": "career_perseverance",
                "required_entities": ["focused professional", "time and perseverance elements"],
                "primary_visual_strategy": "cinematic photorealistic Saturn celestial body with Cassini rings" if has_saturn else "professional overcoming workplace obstacles with patience",
                "fallback_visual_strategy": "professional facing workplace obstacles, focused perseverance at desk with hourglass and warm natural lamp light",
                "fallback_generation_prompt": (
                    "cinematic photorealistic 9:16 vertical luxury photograph of a determined professional sitting at a wooden work desk with an ancient hourglass, papers, warm morning window light, atmospheric depth, focused perseverance, 35mm film grain, 8k resolution, no text overlays, no watermarks, no cgi, no cartoons, no planets"
                ),
            }

        # Check Category B: 12th house / isolation / solitude / foreign lands / quiet contemplation / subconscious
        isolation_keywords = [
            "12th house", "twelfth house", "12th bhav", "12वां", "बारहवां", "isolation",
            "solitude", "isolated", "foreign", "overseas", "distant land", "subconscious",
            "sleep", "dream", "moksha", "meditation", "contemplation", "अकेलापन", "एकांत",
            "विदेश", "बारहवां भाव", "ध्यान", "मोक्ष"
        ]
        if any(k in spoken for k in isolation_keywords):
            return {
                "visual_intent": "solitude_and_contemplation",
                "required_entities": ["solitary contemplative figure", "distant tranquil landscape"],
                "primary_visual_strategy": "12th house Vedic chart contemplation" if has_kundli else "solitary contemplative traveler on distant tranquil horizon",
                "fallback_visual_strategy": "solitary figure contemplating on a distant misty mountain ridge overlooking foreign horizon in quiet dawn light",
                "fallback_generation_prompt": (
                    "cinematic photorealistic 9:16 vertical luxury photograph of a solitary contemplative traveler standing on a misty tranquil highland at dawn overlooking vast distant horizons, quiet peace, soft atmospheric mist, ethereal morning illumination, 35mm film grain, 8k resolution, no text overlays, no watermarks, no cgi, no cartoons, no chart"
                ),
            }

        # Check Category C: Financial pressure / wealth / debts / expenses / economic stress / savings
        finance_keywords = [
            "wealth", "money", "finance", "financial", "debt", "debts", "savings",
            "income", "expenses", "loss", "losses", "balance", "ledger", "budget",
            "monetary", "धन", "पैसा", "आर्थिक", "कर्ज", "बचत", "खर्च", "नुकसान", "घाटा"
        ]
        if any(k in spoken for k in finance_keywords):
            return {
                "visual_intent": "financial_equilibrium",
                "required_entities": ["financial ledger", "brass balance scales", "vintage coins"],
                "primary_visual_strategy": "financial resources and monetary equilibrium",
                "fallback_visual_strategy": "vintage brass balance scales weighing coins on an antique oak ledger table under focused warm amber directional light",
                "fallback_generation_prompt": (
                    "cinematic photorealistic 9:16 vertical luxury photograph of classical brass balance scales with golden coins and an open leather ledger on an oak table, dramatic warm directional side lighting, timeless financial contemplation, 35mm film grain, 8k resolution, no text overlays, no watermarks, no cgi, no cartoons, no planets"
                ),
            }

        # Check Category D: Health / nervous system / vitality / physical calm / healing / biology
        health_keywords = [
            "health", "nervous system", "neural", "brain", "healing", "vitality",
            "body", "energy", "calm", "wellness", "stress", "swasthya", "स्वास्थ्य",
            "तंत्रिका", "आरोग्य", "ऊर्जा", "तनाव", "शांति"
        ]
        if any(k in spoken for k in health_keywords):
            return {
                "visual_intent": "biological_vitality_and_calm",
                "required_entities": ["neural synapse or serene vital calm"],
                "primary_visual_strategy": "neural balance and bio-electric calm",
                "fallback_visual_strategy": "tranquil serene forest with morning sunlight filtering through ancient cedar trees, radiating natural biological calm and vitality",
                "fallback_generation_prompt": (
                    "cinematic photorealistic 9:16 vertical luxury photograph of a sun-drenched serene cedar forest canopy at sunrise, golden god rays filtering through pine needles, dew drops, peaceful revitalizing morning atmosphere, 35mm film grain, 8k resolution, no text overlays, no watermarks, no cgi, no cartoons"
                ),
            }

        # Check Category E: Relationships / marriage / partnership / 7th house / love / harmony
        relationship_keywords = [
            "relationship", "relationships", "marriage", "partner", "partnership",
            "7th house", "seventh house", "7th bhav", "love", "spouse", "satva bhav",
            "सातवां", "विवाह", "संबंध", "सातवां भाव", "जीवनसाथी", "प्रेम"
        ]
        if any(k in spoken for k in relationship_keywords):
            return {
                "visual_intent": "relational_harmony",
                "required_entities": ["two harmonious silhouettes", "warm twilight horizon"],
                "primary_visual_strategy": "relational partnership and 7th house dynamics",
                "fallback_visual_strategy": "two respectful partner silhouettes walking side by side toward a warm golden sunset horizon in an open peaceful meadow",
                "fallback_generation_prompt": (
                    "cinematic photorealistic 9:16 vertical luxury photograph of two elegant silhouettes walking side by side along a tranquil path towards a glowing golden amber sunset, soft lens flare, emotional harmony, 35mm film grain, 8k resolution, no text overlays, no watermarks, no cgi, no cartoons"
                ),
            }

        # Check Category F: Explicit Saturn (when Saturn is explicitly mentioned)
        if has_saturn:
            return {
                "visual_intent": "saturn_cosmic_governance",
                "required_entities": ["Saturn celestial sphere with physical rings"],
                "primary_visual_strategy": "cinematic photorealistic Saturn celestial body with Cassini rings and atmospheric bands",
                "fallback_visual_strategy": "ancient stone sundial in quiet misty courtyard marking cosmic time and karmic discipline",
                "fallback_generation_prompt": (
                    "cinematic photorealistic 9:16 vertical luxury photograph of an ancient weathered stone sundial in a quiet monastery stone courtyard, soft morning mist, shadow marking time, solemn discipline and perseverance, 35mm film grain, 8k resolution, no text overlays, no watermarks, no cgi, no cartoons"
                ),
            }

        # Check Category CTA: Call to Action / DM Consultation / Sacred Guidance
        cta_keywords = ["comment", "कमेंट", "dm", "save", "सेव", "guidance", "consultation", "परामर्श", "मार्गदर्शन"]
        if any(k in spoken for k in cta_keywords):
            return {
                "visual_intent": "sacred_consultation_guidance",
                "required_entities": ["astrology consultation study", "antique scroll", "warm study lamp"],
                "primary_visual_strategy": "reverent Vedic astrologer consultation desk with authentic parchment charts and brass study lamp",
                "fallback_visual_strategy": "authentic ancient astrological consultation study with parchment scroll and brass lamp",
                "fallback_generation_prompt": (
                    "cinematic photorealistic 9:16 vertical luxury photograph of an authentic Vedic astrologer consultation desk with handwritten horoscope charts on parchment, antique brass reading lamp, clean dark wood desk, thoughtful scholarly ambiance, 35mm film grain, 8k resolution, no text overlays, no watermarks, no cgi, no cartoons"
                ),
            }

        # Check Category G: Kundli Chart (strictly if explicitly in narration)
        if has_kundli:
            return {
                "visual_intent": "kundli_chart_analysis",
                "required_entities": ["authentic Vedic Kundli birth chart"],
                "primary_visual_strategy": "authentic Vedic Kundli birth chart parchment with illuminated Sanskrit glyphs",
                "fallback_visual_strategy": "vintage brass navigational compass resting on an antique parchment map beside a glowing oil lantern",
                "fallback_generation_prompt": (
                    "cinematic photorealistic 9:16 vertical luxury photograph of an ornate brass navigational compass resting on an aged parchment navigational chart beside an amber oil lamp on dark mahogany wood, warm soft glow, exploration and destiny, 35mm film grain, 8k resolution, no text overlays, no watermarks, no cgi, no cartoons"
                ),
            }

        # Default Category H: General wisdom / destiny / karma / philosophical guidance
        return {
            "visual_intent": "philosophical_guidance",
            "required_entities": ["antique brass compass", "parchment map", "warm study"],
            "primary_visual_strategy": "philosophical reflection and life direction",
            "fallback_visual_strategy": "vintage brass navigational compass resting on an antique parchment map beside a glowing oil lantern",
            "fallback_generation_prompt": (
                "cinematic photorealistic 9:16 vertical luxury photograph of an ornate brass navigational compass resting on an aged parchment navigational chart beside an amber oil lamp on dark mahogany wood, warm soft glow, exploration and destiny, 35mm film grain, 8k resolution, no text overlays, no watermarks, no cgi, no cartoons"
            ),
        }

    @classmethod
    def plan_scene_visual(
        cls,
        scene_dict: Dict[str, Any],
        scene_idx: int,
        total_scenes: int,
        topic: str = "",
        prev_scene: Optional[Dict[str, Any]] = None,
        next_scene: Optional[Dict[str, Any]] = None,
        diversity_tracker: Optional[Any] = None,
    ) -> SceneVisualPlan:
        """
        Plans a single scene's visual specification based strictly on its own content,
        driven by SceneVisualIntelligence for emotion, meaning, and visual metaphor.
        """
        from app.video.scene_visual_intelligence import SceneVisualIntelligence, ReelVisualDiversityTracker
        tracker = diversity_tracker or ReelVisualDiversityTracker()

        scene_id = f"scene_{scene_idx + 1}"
        spoken = scene_dict.get("spoken_line", "").strip()
        on_screen = scene_dict.get("on_screen_text", "").strip()
        vis_desc = scene_dict.get("visual_description", "").strip()
        est_duration = float(scene_dict.get("estimated_seconds", 4.0))

        # Resolve niche visual adapter specification FIRST
        from app.video.niche_visual_adapters import NicheVisualAdapterRegistry
        niche_ident = scene_dict.get("niche")
        if not niche_ident:
            full_check_text = f"{spoken} {on_screen} {topic}".lower()
            if any(k in full_check_text for k in [
                "kundli", "kundali", "कुंडली", "शनि", "shani", "saturn", "jyotish",
                "astrolog", "horoscope", "ग्रह", "भाव", "राहु", "केतु", "बृहस्पति",
                "spiritual", "spirituality", "rudraksh", "रुद्राक्ष", "crystal", "pyrite", "gemstone", "shiva"
            ]):
                niche_ident = "astrology_spirituality"
            else:
                niche_ident = topic
        adapter = NicheVisualAdapterRegistry.get_adapter(niche_ident)
        ad_spec = adapter.resolve_scene_visual(scene_dict, topic, scene_idx, total_scenes)
        is_astrology = (adapter.niche_id in ("astrology_spirituality", "astrology_vedic", "astrology"))

        scene_text = f"{spoken} {on_screen}".strip()

        # Execute SceneVisualIntelligence
        spec = SceneVisualIntelligence.analyze_scene(
            scene_dict=scene_dict,
            scene_idx=scene_idx,
            total_scenes=total_scenes,
            prev_scene=prev_scene,
            next_scene=next_scene,
            topic=topic,
            diversity_tracker=tracker,
        )

        # Baseline mandatory exclusions
        forbidden = [
            "text overlays", "watermarks", "CGI cartoons", "synthetic 3D rings",
            "insects", "food", "wireframes", "distorted anatomy"
        ]

        if is_astrology:
            matched_scene = cls.detect_scene_entity(scene_text)
            matched_topic = cls.detect_scene_entity(topic)

            # Anti-astrology template enforcement for astrology scenes without explicit keywords
            if not any(k in scene_text.lower() for k in ["planet", "saturn", "jupiter", "mars", "moon", "sun", "venus", "mercury", "शनि", "ग्रह"]):
                forbidden.append("floating planets in space")
            if not any(k in scene_text.lower() for k in ["zodiac", "kundli", "राशि", "कुंडली", "chart"]):
                forbidden.append("generic zodiac wheel")
            if not any(k in scene_text.lower() for k in ["temple", "mandir", "मंदिर", "sanctum"]):
                forbidden.append("generic cartoon temple")

            if matched_scene:
                for exc in matched_scene[1].get("exclusions", []):
                    if exc not in forbidden:
                        forbidden.append(exc)

            if matched_topic and (not matched_scene or matched_topic[0] != matched_scene[0]):
                if matched_topic[1]["name"] not in forbidden:
                    forbidden.append(matched_topic[1]["name"])
                for obj in matched_topic[1].get("objects", []):
                    if obj not in forbidden:
                        forbidden.append(obj)

            is_generic_spec = not spec.subject or any(w in spec.subject.lower() for w in ["protagonist", "expressive", "solitary", "person", "embodying"])
            is_scene_relevant = False
            if matched_scene and spec.subject:
                is_scene_relevant = any(k in spec.subject.lower() for k in matched_scene[1].get("keywords", []))

            if matched_scene and (not is_scene_relevant or is_generic_spec):
                primary_subject = matched_scene[1]["name"]
                action = matched_scene[1]["default_action"]
                environment = matched_scene[1]["default_setting"]
                req_objs = copy.deepcopy(matched_scene[1].get("objects", [primary_subject]))
            else:
                primary_subject = spec.subject or (matched_scene[1]["name"] if matched_scene else ad_spec.primary_subject)
                action = spec.action or (matched_scene[1]["default_action"] if matched_scene else ad_spec.object_motion)
                environment = spec.environment or (matched_scene[1]["default_setting"] if matched_scene else ad_spec.environment)
                req_objs = [primary_subject]

            # Enhance kundli_chart with dynamic house and planet intelligence
            if matched_scene and matched_scene[0] == "kundli_chart" and any(k in scene_text.lower() for k in ["kundli", "कुंडली", "birth chart", "जन्मपत्रिका"]):
                from app.video.kundli_chart_generator import KundliChartGenerator, HOUSE_METADATA
                h_num, p_name = KundliChartGenerator.extract_house_and_planet(scene_text)
                if h_num and h_num in HOUSE_METADATA:
                    meta = HOUSE_METADATA[h_num]
                    p_clause = f" with {p_name}" if p_name else ""
                    primary_subject = f"authentic Vedic Kundli birth chart with illuminated {meta['name_en']}{p_clause}"
                    action = f"radiant amber-gold light specifically illuminating the {meta['name_en']} ({meta['sanskrit']}) grid with Sanskrit glyphs"
                    req_objs = [f"diamond Kundli chart with glowing {meta['name_en']}", f"Sanskrit {meta['sanskrit']} markings"]

            secondary_subjects = ad_spec.secondary_subjects
            entity_key = matched_scene[0] if matched_scene else spec.emotion.lower()
            sanitized_lighting = spec.lighting or ad_spec.lighting or "warm natural golden lighting"
            sanitized_comp = spec.composition or "cinematic vertical 9:16 framing"
        else:
            # NON-ASTROLOGY NICHE: Strictly bar all astrology tokens and preserve adapter multi-subject decisions
            matched_scene = None
            matched_topic = None
            primary_subject = ad_spec.primary_subject
            secondary_subjects = list(ad_spec.secondary_subjects or ["Supporting Contextual Elements"])
            action = ad_spec.object_motion or "dynamic spatial movement"
            environment = ad_spec.environment
            req_objs = [primary_subject] + [s for s in secondary_subjects if s != primary_subject]

            # Strict anti-astrology quarantine
            forbidden.extend([
                "saturn", "shani", "kundli", "kundali", "horoscope chart", "vedic chart",
                "havan", "temple oil lamps", "sacred flames", "rudraksha beads",
                "floating planets in space", "generic zodiac wheel", "generic cartoon temple",
                "jyotish", "deva", "puja", "shiva lingam", "gemstone", "astrology chart",
                "celestial spheres with cassini rings"
            ])

            entity_key = ad_spec.object_3d_type
            sanitized_lighting = ad_spec.lighting or "dynamic cinematic lighting"
            sanitized_comp = ad_spec.camera_motion or "cinematic vertical 9:16 framing"

        # Sanitize spec lighting and composition against forbidden elements
        for exc in forbidden:
            exc_clean = exc.lower().strip()
            if exc_clean and exc_clean not in {"3d renders", "cgi cartoons", "animated illustrations", "wireframes", "cartoons", "cgi", "drawings", "text overlays", "watermarks"}:
                pattern = re.compile(rf"\b{re.escape(exc_clean)}\b", re.IGNORECASE)
                sanitized_lighting = pattern.sub("", sanitized_lighting)
                sanitized_comp = pattern.sub("", sanitized_comp)

        clean_gen_prompt = (
            f"cinematic photorealistic 9:16 vertical luxury photograph of {primary_subject}, "
            f"featuring {', '.join(secondary_subjects[:2]) if secondary_subjects else 'supporting context'}, "
            f"{action}, environment: {environment}, lighting: {sanitized_lighting}, composition: {sanitized_comp}, "
            f"warm 35mm film grain, 8k resolution, authentic organic textures, "
            f"no text overlays, no watermarks, no cgi cartoons, no flat solid colors"
        )

        # Resolve script-first semantic intent and strategies with niche awareness
        semantic_info = cls.resolve_semantic_strategies(narration=scene_text, topic=topic, niche=adapter.niche_id)

        plan = SceneVisualPlan(
            scene_id=scene_id,
            scene_idx=scene_idx,
            exact_narration=spoken or on_screen,
            core_meaning=spec.core_meaning,
            main_subject=primary_subject,
            subject_action=action,
            environment=environment,
            time_of_day="morning golden hour" if is_astrology else "modern ambient",
            mood=ad_spec.mood or spec.emotion,
            composition=sanitized_comp,
            camera_framing=ad_spec.camera_motion or spec.camera_angle,
            lighting=sanitized_lighting,
            color_palette=ad_spec.color_palette or spec.color_palette,
            visual_style=ad_spec.visual_type,
            required_visual_elements=req_objs,
            forbidden_visual_elements=forbidden,
            continuity_requirements=spec.continuity_notes if is_astrology else "Maintain cinematic tone and visual continuity.",
            aspect_ratio="9:16",
            generation_prompt=clean_gen_prompt,
            validation_criteria=[primary_subject.split()[0].lower()],
            entity_key=entity_key,
            estimated_duration=est_duration,
            emotion=spec.emotion,
            emotion_intensity=spec.emotion_intensity,
            viewer_feeling=spec.viewer_feeling,
            visual_concept=(spec.visual_concept or ad_spec.scene_description) if is_astrology else ad_spec.scene_description,
            visual_metaphor=spec.visual_metaphor if is_astrology else f"Strategic focus in {adapter.niche_name}",
            camera_angle=spec.camera_angle,
            continuity_notes=spec.continuity_notes if is_astrology else "Maintain cinematic tone and visual continuity.",
            image_prompt=clean_gen_prompt,
            visual_intent=semantic_info["visual_intent"],
            required_entities=semantic_info["required_entities"],
            primary_visual_strategy=semantic_info["primary_visual_strategy"],
            fallback_visual_strategy=semantic_info["fallback_visual_strategy"],
            fallback_generation_prompt=semantic_info["fallback_generation_prompt"],
            used_fingerprints=[],
            validation_passed=False,
            is_valid=True,
            visual_type=ad_spec.visual_type,
            object_3d_type=ad_spec.object_3d_type,
            _primary_subject=primary_subject,
            secondary_subjects=secondary_subjects,
            niche=adapter.niche_id,
            scene_description=(spec.visual_concept or ad_spec.scene_description) if is_astrology else ad_spec.scene_description,
            camera_motion=ad_spec.camera_motion,
            object_motion=ad_spec.object_motion,
            particle_effects=ad_spec.particle_effects,
            duration=est_duration,
            transition=ad_spec.transition,
            asset_requirements=ad_spec.asset_requirements,
        )
        return cls.validate_and_repair_plan(plan)

    @classmethod
    def _legacy_plan_scene_visual(
        cls,
        scene_dict: Dict[str, Any],
        scene_idx: int,
        total_scenes: int,
        topic: str = "",
    ) -> SceneVisualPlan:
        """
        Plans a single scene's visual specification based strictly on its own content.
        
        RELEVANCE-AWARE CONTEXT & TOPIC ISOLATION (TASK 4):
        - The scene's own narration is parsed first for concrete entities.
        - If the scene has a concrete entity, the Reel's overall topic is STRICTLY
          barred from overriding it.
        - If the topic entity is a physical object that conflicts with the scene's entity
          (e.g. topic is 'rudraksha_bead' and scene is 'nervous_system'), the topic entity
          is added to 'forbidden_visual_elements' so the AI image generator never hallucinates
          the topic object into the scene.
        """
        scene_id = f"scene_{scene_idx + 1}"
        spoken = scene_dict.get("spoken_line", "").strip()
        on_screen = scene_dict.get("on_screen_text", "").strip()
        vis_desc = scene_dict.get("visual_description", "").strip()
        est_duration = float(scene_dict.get("estimated_seconds", 4.0))

        # Scene text strictly excluding topic
        scene_text = f"{spoken} {on_screen} {vis_desc}".strip()

        # Step 1: Detect entity in scene text
        matched_scene = cls.detect_scene_entity(scene_text)

        # Step 2: Detect topic entity for contamination prevention
        matched_topic = cls.detect_scene_entity(topic)

        matched_entity_key: Optional[str] = None
        matched_entity_def: Optional[Dict[str, Any]] = None
        topic_isolated = False

        if matched_scene:
            matched_entity_key, matched_entity_def = matched_scene
            # Topic isolation active: if scene has its own entity different from topic entity
            if matched_topic and matched_topic[0] != matched_entity_key:
                topic_isolated = True
                logger.debug(
                    f"[SceneVisualPlanner] Scene {scene_idx + 1} isolated: "
                    f"Scene entity '{matched_entity_key}' overrides topic entity '{matched_topic[0]}'."
                )
        elif vis_desc and len(vis_desc.split()) >= 4 and not any(w in vis_desc.lower() for w in ["generic", "placeholder", "image"]):
            # Explicit rich visual description provided by director
            primary_sub = re.sub(r"^(cinematic\s+)?(photorealistic\s+)?(shot\s+of\s+)?", "", vis_desc, flags=re.I).strip()
            prompt = (
                f"cinematic photorealistic 9:16 vertical luxury photograph of {primary_sub}, "
                f"masterwork lighting, warm 35mm film grain, 8k resolution, authentic organic details, "
                f"no text, no watermark, no CGI cartoons, no geometric wireframes"
            )
            forbidden = ["food", "insects", "synthetic 3D rings", "text overlays", "watermarks"]
            if matched_topic:
                forbidden.append(matched_topic[1]["name"])

            plan = SceneVisualPlan(
                scene_id=scene_id,
                scene_idx=scene_idx,
                exact_narration=spoken,
                core_meaning=on_screen or primary_sub[:40],
                main_subject=primary_sub,
                subject_action="composed naturally in serene environment",
                environment="atmospheric background with cinematic depth",
                time_of_day="morning golden hour",
                mood="contemplative, cinematic",
                composition="centered hero composition with balanced headroom",
                camera_framing="50mm prime lens, shallow depth of field",
                lighting="soft natural window light with subtle rim reflection",
                color_palette="warm gold, deep amber, rich earth tones",
                visual_style="cinematic photorealistic 35mm film photograph, 9:16 vertical, masterwork lighting",
                required_visual_elements=[primary_sub],
                forbidden_visual_elements=forbidden,
                generation_prompt=prompt,
                validation_criteria=[primary_sub.split()[0].lower()],
                entity_key="custom_director_spec",
                estimated_duration=est_duration,
            )
            return cls.validate_and_repair_plan(plan)

        # Step 3: Call-to-action scene (last scene) fallback
        if not matched_entity_def and scene_idx == total_scenes - 1:
            # Match the CTA action or brand discussion rather than forcing sacred temple lamps
            matched_entity_key = "astrology_consultation"
            matched_entity_def = cls.SPECIFIC_ENTITIES.get("astrology_consultation", cls.SPECIFIC_ENTITIES["sacred_temple_lamps"])

        # Step 4: If still unmatched, use topic as secondary background theme
        if not matched_entity_def and matched_topic:
            matched_entity_key, matched_entity_def = matched_topic

        # Step 5: Default dignified scholarly baseline if completely unmatched
        if not matched_entity_def:
            matched_entity_key = "astrology_consultation"
            matched_entity_def = cls.SPECIFIC_ENTITIES["astrology_consultation"]

        # Construct visual plan fields
        primary_name = matched_entity_def["name"]
        default_action = matched_entity_def["default_action"]
        default_setting = matched_entity_def["default_setting"]
        req_objs = copy.deepcopy(matched_entity_def.get("objects", []))
        exclusions = copy.deepcopy(matched_entity_def.get("exclusions", []))
        time_of_day = matched_entity_def.get("time_of_day", "morning golden hour")
        mood = matched_entity_def.get("mood", "reverent, serene")
        composition = matched_entity_def.get("composition", "medium hero composition")
        camera_framing = matched_entity_def.get("camera_framing", "50mm natural lens, shallow depth of field")
        lighting = matched_entity_def.get("lighting", "soft natural light with gentle rim highlight")
        color_palette = matched_entity_def.get("color_palette", "warm gold, deep amber, earth tones")

        # TOPIC CONTAMINATION ENFORCEMENT:
        # If topic was isolated, explicitly forbid the topic's physical entity in this scene
        if topic_isolated and matched_topic:
            topic_entity_name = matched_topic[1]["name"]
            if topic_entity_name not in exclusions:
                exclusions.append(topic_entity_name)
            for obj in matched_topic[1].get("objects", []):
                if obj not in exclusions:
                    exclusions.append(obj)

        # Build prompt strictly adhering to photorealistic 9:16 vertical standard
        prompt = (
            f"cinematic photorealistic 9:16 vertical luxury photograph of {primary_name}, "
            f"{default_action}, {default_setting}, "
            f"lighting: {lighting}, {composition}, "
            f"warm 35mm film grain, 8k resolution, authentic organic textures, "
            f"no text, no watermark, no CGI cartoons, no geometric wireframes"
        )

        val_criteria = [w.lower() for w in req_objs[:2]]
        val_criteria.append(matched_entity_key)

        plan = SceneVisualPlan(
            scene_id=scene_id,
            scene_idx=scene_idx,
            exact_narration=spoken,
            core_meaning=on_screen or primary_name[:40],
            main_subject=primary_name,
            subject_action=default_action,
            environment=default_setting,
            time_of_day=time_of_day,
            mood=mood,
            composition=composition,
            camera_framing=camera_framing,
            lighting=lighting,
            color_palette=color_palette,
            visual_style="cinematic photorealistic 35mm film photograph, 9:16 vertical, masterwork lighting",
            required_visual_elements=req_objs,
            forbidden_visual_elements=exclusions,
            generation_prompt=prompt,
            validation_criteria=val_criteria,
            entity_key=matched_entity_key,
            estimated_duration=est_duration,
        )
        return cls.validate_and_repair_plan(plan)

    @classmethod
    def create_scene_visual_plan(
        cls,
        scene: Dict[str, Any],
        topic: str = "",
        scene_idx: int = 0,
        total_scenes: int = 5,
    ) -> SceneVisualPlan:
        """Alias for plan_scene_visual supporting varied keyword arguments."""
        return cls.plan_scene_visual(scene_dict=scene, scene_idx=scene_idx, total_scenes=total_scenes, topic=topic)

    # =========================================================================
    # VALIDATION & AUTOMATIC REPAIR (TASK 5)
    # =========================================================================
    @classmethod
    def validate_and_repair_plan(cls, plan: SceneVisualPlan) -> SceneVisualPlan:
        """
        Validates every scene visual plan and repairs any missing, generic,
        or contradictory elements. Guarantees niche purity and non-astrology quarantine.
        """
        repaired = copy.deepcopy(plan)
        errors: List[str] = []
        is_astrology = (getattr(repaired, "niche", "") in ("astrology_spirituality", "astrology_vedic", "astrology"))

        from app.video.niche_visual_adapters import NicheVisualAdapterRegistry
        from app.video.engine_3d import Engine3D
        adapter = NicheVisualAdapterRegistry.get_adapter(repaired.niche)

        # Ensure semantic strategies are populated with niche awareness
        if not getattr(repaired, "fallback_visual_strategy", None):
            sem = cls.resolve_semantic_strategies(repaired.exact_narration, niche=repaired.niche)
            repaired.visual_intent = getattr(repaired, "visual_intent", "") or sem["visual_intent"]
            repaired.required_entities = getattr(repaired, "required_entities", []) or sem["required_entities"]
            repaired.primary_visual_strategy = getattr(repaired, "primary_visual_strategy", "") or sem["primary_visual_strategy"]
            repaired.fallback_visual_strategy = sem["fallback_visual_strategy"]
            repaired.fallback_generation_prompt = sem["fallback_generation_prompt"]

        # 1. Subject validation
        generic_words = {"placeholder", "image", "visual", "something", "tbd", "graphic", "picture", "generic", "undefined"}
        subj = getattr(repaired, "main_subject", "") or getattr(repaired, "_primary_subject", "")
        if not subj or len(subj.strip()) < 3 or any(w == subj.lower().strip() for w in generic_words):
            if any(w == subj.lower().strip() for w in generic_words):
                errors.append(f"Generic main_subject detected: '{subj}'.")
            else:
                errors.append("Empty or trivial main_subject.")

            if not is_astrology:
                ad_spec = adapter.resolve_scene_visual(
                    {"spoken_line": repaired.exact_narration, "on_screen_text": repaired.core_meaning},
                    topic="",
                    scene_idx=repaired.scene_idx,
                    total_scenes=5,
                )
                repaired.main_subject = ad_spec.primary_subject
                repaired._primary_subject = ad_spec.primary_subject
                repaired.secondary_subjects = ad_spec.secondary_subjects
                repaired.entity_key = ad_spec.object_3d_type
            else:
                sem = cls.resolve_semantic_strategies(repaired.exact_narration, niche="astrology")
                repaired.main_subject = sem["required_entities"][0] if sem["required_entities"] else "contemplative subject reflecting on cosmic guidance"
                repaired._primary_subject = repaired.main_subject
                repaired.entity_key = sem["visual_intent"]

        # 2. Composition validation
        if not repaired.composition:
            repaired.composition = "centered hero composition with balanced 9:16 vertical headroom"
        if not repaired.camera_framing:
            repaired.camera_framing = "50mm cinematic lens, shallow depth of field"
        if not repaired.lighting:
            repaired.lighting = "warm golden hour lighting with soft atmospheric diffusion" if is_astrology else "dynamic cinematic lighting"
        elif "gold" in repaired.lighting.lower() and "golden" not in repaired.lighting.lower():
            repaired.lighting += ", warm golden radiance"
        if not repaired.color_palette:
            repaired.color_palette = "warm gold, deep amber, dark charcoal" if is_astrology else "obsidian, electric cyan, vibrant accents"

        # 3. Contradiction repairs
        if "midnight" in repaired.time_of_day.lower() and "bright daylight" in repaired.lighting.lower():
            errors.append("Contradictory lighting vs time of day.")
            repaired.lighting = "soft silvery moonlight and subtle deep blue ambient fill"

        # 4. Mandatory exclusions
        mandatory_exclusions = ["text overlays", "watermarks", "synthetic 3D rings", "CGI cartoons", "insects", "food"]
        if not is_astrology:
            mandatory_exclusions.extend([
                "saturn", "shani", "kundli", "kundali", "vedic chart", "horoscope chart",
                "temple oil lamps", "sacred flames", "rudraksha beads", "floating planets in space",
                "generic zodiac wheel", "generic cartoon temple"
            ])
        for exc in mandatory_exclusions:
            if exc not in repaired.forbidden_visual_elements:
                repaired.forbidden_visual_elements.append(exc)

        # 5. Aspect ratio enforcement
        repaired.aspect_ratio = "9:16"

        # 6. Rebuild generation prompt if missing or generic
        if not repaired.generation_prompt or len(repaired.generation_prompt.split()) < 8:
            sec_clause = f", featuring {', '.join(repaired.secondary_subjects[:2])}" if getattr(repaired, "secondary_subjects", None) else ""
            repaired.generation_prompt = (
                f"cinematic photorealistic 9:16 vertical luxury photograph of {repaired.main_subject}{sec_clause}, "
                f"{repaired.subject_action}, {repaired.environment}, "
                f"lighting: {repaired.lighting}, {repaired.composition}, "
                f"warm 35mm film grain, 8k resolution, authentic organic textures, "
                f"no text, no watermark, no CGI cartoons, no geometric wireframes"
            )

        # 7. Strict 3D Object Normalization and Niche Alignment
        if not getattr(repaired, "object_3d_type", None) or repaired.object_3d_type in ("unknown", "generic", "auto"):
            ad_spec = adapter.resolve_scene_visual(
                {"spoken_line": repaired.exact_narration, "on_screen_text": repaired.core_meaning},
                topic="",
                scene_idx=repaired.scene_idx,
                total_scenes=5,
            )
            repaired.object_3d_type = ad_spec.object_3d_type or adapter.supported_3d_objects[0]
        repaired.object_3d_type = Engine3D.normalize_3d_object_type(repaired.object_3d_type, niche=repaired.niche)

        repaired.is_valid = True
        repaired.validation_errors = errors
        return repaired

    @classmethod
    def validate_scene_visual_integrity(cls, plan: SceneVisualPlan, niche: str) -> Tuple[bool, List[str]]:
        """
        Validates that a scene visual plan maintains absolute niche integrity,
        has no forbidden astrology elements in non-astrology niches, has valid
        multi-subject specifications, and uses a normalized 3D object identifier.
        """
        violations: List[str] = []
        is_astrology = niche in ("astrology_spirituality", "astrology_vedic", "astrology")

        # 1. Astrology isolation check
        if not is_astrology:
            astrology_tokens = [
                "saturn", "shani", "kundli", "kundali", "vedic", "jyotish", "horoscope",
                "temple", "mandir", "havan", "rudraksha", "deva", "puja", "shiva lingam",
                "zodiac wheel", "celestial body with cassini rings"
            ]
            check_text = (
                f"{plan.primary_subject} {getattr(plan, 'main_subject', '')} "
                f"{' '.join(getattr(plan, 'secondary_subjects', []) or [])} "
                f"{getattr(plan, 'scene_description', '')} {getattr(plan, 'object_3d_type', '')} "
                f"{getattr(plan, 'generation_prompt', '')}"
            ).lower()
            for token in astrology_tokens:
                if token in check_text:
                    violations.append(f"Astrology visual element '{token}' leaked into {niche} scene.")

        # 2. Subject integrity
        subj = plan.primary_subject or getattr(plan, "main_subject", "")
        if not subj or len(subj.strip()) < 3:
            violations.append("Primary subject is missing or trivial.")
        if subj.lower().strip() in ("placeholder", "something", "tbd", "undefined", "generic"):
            violations.append(f"Generic placeholder primary subject: '{subj}'.")

        # 3. 3D Object normalization check
        obj_3d = getattr(plan, "object_3d_type", None)
        if obj_3d:
            from app.video.engine_3d import Engine3D
            norm_3d = Engine3D.normalize_3d_object_type(obj_3d, niche=niche)
            if " " in norm_3d and norm_3d not in ("neural_network", "candlestick_chart", "dna_helix", "barbell_rack"):
                violations.append(f"Unnormalized natural language 3D object type: '{norm_3d}'.")

        return (len(violations) == 0, violations)

    # =========================================================================
    # REEL-WIDE DEDUPLICATION & MULTI-SCENE PLANNING
    # =========================================================================
    @classmethod
    def plan_reel_visuals(
        cls,
        scenes: List[Dict[str, Any]],
        topic: str = "",
    ) -> List[SceneVisualPlan]:
        """
        Plans complete visual specifications for every scene in a Reel,
        and enforces scene-to-scene visual variety using ReelVisualDiversityTracker.
        """
        from app.video.scene_visual_intelligence import ReelVisualDiversityTracker
        tracker = ReelVisualDiversityTracker()
        total = len(scenes)
        plans = []
        for idx, sc in enumerate(scenes):
            prev_sc = scenes[idx - 1] if idx > 0 else None
            next_sc = scenes[idx + 1] if idx + 1 < total else None
            plan = cls.plan_scene_visual(
                scene_dict=sc,
                scene_idx=idx,
                total_scenes=total,
                topic=topic,
                prev_scene=prev_sc,
                next_scene=next_sc,
                diversity_tracker=tracker,
            )
            plans.append(plan)

        # Deduplicate consecutive identical visual entities
        plans = cls.deduplicate_reel_plans(plans)
        return plans

    @classmethod
    def deduplicate_reel_plans(cls, plans: List[SceneVisualPlan]) -> List[SceneVisualPlan]:
        """
        Ensures consecutive scenes do not share the exact same visual framing,
        entity key, or 3D object type. Rotates 3D objects across niche-supported
        entities and varies camera motions to guarantee intra-reel variety.
        """
        seen_entities: Dict[str, int] = {}
        seen_objects: Dict[str, int] = {}
        seen_concepts: Dict[str, int] = {}

        for plan in plans:
            c = plan.visual_concept
            if c:
                seen_concepts[c] = seen_concepts.get(c, 0) + 1
                c_occ = seen_concepts[c]
                if c_occ > 1:
                    plan.visual_concept = f"{c} (Phase {c_occ})"

            k = plan.entity_key
            if k in seen_entities:
                seen_entities[k] += 1
                occurrence = seen_entities[k]
                # Diversify second or third occurrence
                if occurrence == 2:
                    plan.composition = "overhead top-down flat lay perspective"
                    plan.lighting = "dramatic low-key directional candlelight"
                    plan.generation_prompt += ", overhead top-down flat lay perspective, dramatic low-key candlelight"
                elif occurrence >= 3:
                    plan.composition = "extreme macro detail with abstract bokeh background"
                    plan.lighting = "subtle edge rim-lighting against deep shadow"
                    plan.generation_prompt += ", extreme macro detail with abstract bokeh background"
            else:
                seen_entities[k] = 1

            # Ensure 3D object diversity across the reel
            obj = getattr(plan, "object_3d_type", None)
            if obj:
                seen_objects[obj] = seen_objects.get(obj, 0) + 1
                occ = seen_objects[obj]
                if occ > 1:
                    from app.video.niche_visual_adapters import NicheVisualAdapterRegistry
                    adapter = NicheVisualAdapterRegistry.get_adapter(plan.niche)
                    supp = adapter.supported_3d_objects
                    if len(supp) > 1:
                        next_obj = supp[(supp.index(obj) + occ - 1) % len(supp)] if obj in supp else supp[occ % len(supp)]
                        plan.object_3d_type = next_obj
                    cams = ["dolly_in", "orbit_clockwise", "wide_angle", "reveal_shot", "floating_drift"]
                    plan.camera_motion = cams[occ % len(cams)]

        return plans
