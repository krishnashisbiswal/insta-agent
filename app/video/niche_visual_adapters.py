"""
Niche-Independent Visual Adapter Architecture.

Provides modular, extensible visual vocabularies, motion profiles, 3D object mappings,
scene templates, and fallback strategies for all supported content niches.
Guarantees that no niche inherits unrelated fallbacks (e.g. tech never receives Kundli or Saturn).
Supports dynamic registration of custom user-defined niches without modifying core renderers.
"""

from __future__ import annotations

import logging
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger("NicheVisualAdapters")


@dataclass
class VisualSceneSpec:
    """Structured visual instructions derived from the script for a single scene."""
    visual_type: str  # "procedural_3d", "photographic_motion", "generative_visual", "abstract_motion"
    primary_subject: str
    secondary_subjects: List[str] = field(default_factory=list)
    niche: str = "generic"
    scene_description: str = ""
    environment: str = "studio"
    camera_motion: str = "orbit_clockwise"  # "orbit_clockwise", "dolly_in", "dolly_out", "tracking_pan", "floating_drift"
    object_motion: str = "axial_rotation"   # "axial_rotation", "orbital_revolution", "floating_pulse", "expanding_glow"
    lighting: str = "cinematic_chiaroscuro" # "cinematic_chiaroscuro", "neon_cyber", "warm_golden", "clean_studio"
    particle_effects: str = "stardust_nebula" # "stardust_nebula", "golden_bokeh_rays", "cyber_matrix_dust", "ambient_floating", "none"
    color_palette: str = "gold_black"
    accent_color: Tuple[int, int, int] = (255, 215, 0)
    bg_style: str = "space"  # "space", "cyber", "crypto", "athletic", "clinical", "sepia", "studio"
    object_3d_type: Optional[str] = None
    mood: str = "authoritative"
    duration: float = 4.0
    transition: str = "fade"
    asset_requirements: Dict[str, Any] = field(default_factory=dict)
    topic_badge: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "visual_type": self.visual_type,
            "primary_subject": self.primary_subject,
            "secondary_subjects": self.secondary_subjects,
            "niche": self.niche,
            "scene_description": self.scene_description,
            "environment": self.environment,
            "camera_motion": self.camera_motion,
            "object_motion": self.object_motion,
            "lighting": self.lighting,
            "particle_effects": self.particle_effects,
            "color_palette": self.color_palette,
            "accent_color": list(self.accent_color),
            "bg_style": self.bg_style,
            "object_3d_type": self.object_3d_type,
            "mood": self.mood,
            "duration": self.duration,
            "transition": self.transition,
            "asset_requirements": self.asset_requirements,
            "topic_badge": self.topic_badge,
        }


class BaseVisualAdapter(ABC):
    """Abstract base class for all niche visual adapters."""
    niche_id: str
    niche_name: str
    visual_vocabulary: List[str]
    motion_profiles: List[str]
    color_palettes: Dict[str, Tuple[int, int, int]]
    supported_3d_objects: List[str]

    @abstractmethod
    def resolve_scene_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        """Derive structured scene visual instructions from the actual scene narration."""
        pass

    @abstractmethod
    def get_fallback_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        """Provide a safe, strictly niche-appropriate fallback when specific matching fails."""
        pass


# ---------------------------------------------------------------------------
# 1. ASTROLOGY & SPIRITUALITY ADAPTER
# ---------------------------------------------------------------------------
class AstrologySpiritualityAdapter(BaseVisualAdapter):
    niche_id = "astrology_spirituality"
    niche_name = "Astrology & Spirituality"
    visual_vocabulary = [
        "saturn", "shani", "jupiter", "guru", "mars", "mangal", "sun", "surya", "moon", "chandra",
        "venus", "shukra", "mercury", "budh", "rahu", "ketu", "kundli", "birth chart", "gemstone",
        "emerald", "blue sapphire", "yellow sapphire", "ruby", "diamond", "yantra", "parchment", "temple"
    ]
    motion_profiles = ["celestial_orbit", "parchment_tilt", "mystic_glow", "orbital_revolution"]
    color_palettes = {
        "gold": (255, 215, 0),
        "amber": (245, 158, 11),
        "indigo": (147, 92, 255),
        "crimson": (239, 68, 68),
        "emerald": (16, 185, 129),
        "sapphire": (35, 95, 235),
    }
    supported_3d_objects = [
        "saturn", "jupiter", "mars", "sun", "moon", "venus", "mercury", "rahu", "ketu",
        "kundli_chart_3d", "gemstone_3d", "sacred_yantra_3d", "zodiac_wheel_3d", "karmic_vortex_3d"
    ]

    def resolve_scene_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        txt = f"{scene_dict.get('spoken_line', '')} {scene_dict.get('on_screen_text', '')} {topic}".lower()

        # Gemstones
        if any(k in txt for k in ["emerald", "panna", "पन्ना"]):
            return VisualSceneSpec(
                visual_type="procedural_3d",
                primary_subject="Emerald Gemstone",
                secondary_subjects=["Budha", "Crystalline Facets", "Mercury Energy"],
                niche=self.niche_id,
                scene_description="Macro brilliant-cut vivid green Emerald gemstone levitating and rotating with crystalline refraction",
                environment="sacred_crystal_sanctum",
                camera_motion="dolly_in",
                object_motion="axial_rotation",
                lighting="warm_golden",
                particle_effects="golden_bokeh_rays",
                color_palette="emerald_gold",
                accent_color=self.color_palettes["emerald"],
                bg_style="space",
                object_3d_type="gemstone_3d",
                asset_requirements={"gem_type": "emerald", "radius": 240},
                topic_badge="EMERALD REMEDY",
            )
        if any(k in txt for k in ["blue sapphire", "neelam", "नीलम"]):
            return VisualSceneSpec(
                visual_type="procedural_3d",
                primary_subject="Blue Sapphire Gemstone",
                secondary_subjects=["Saturn", "Shani", "Velvety Blue Luster"],
                niche=self.niche_id,
                scene_description="Macro brilliant-cut royal Blue Sapphire gemstone rotating with deep blue refractive glints",
                environment="sacred_crystal_sanctum",
                camera_motion="dolly_in",
                object_motion="axial_rotation",
                lighting="cinematic_chiaroscuro",
                particle_effects="stardust_nebula",
                color_palette="sapphire_gold",
                accent_color=self.color_palettes["sapphire"],
                bg_style="space",
                object_3d_type="gemstone_3d",
                asset_requirements={"gem_type": "blue_sapphire", "radius": 240},
                topic_badge="NEELAM REMEDY",
            )
        if any(k in txt for k in ["yellow sapphire", "pukhraj", "पुखराज"]):
            return VisualSceneSpec(
                visual_type="procedural_3d",
                primary_subject="Yellow Sapphire Gemstone",
                secondary_subjects=["Jupiter", "Guru", "Golden Brilliance"],
                niche=self.niche_id,
                scene_description="Macro brilliant-cut Ceylon Yellow Sapphire gemstone glowing like sunshine",
                environment="sacred_crystal_sanctum",
                camera_motion="dolly_in",
                object_motion="axial_rotation",
                lighting="warm_golden",
                particle_effects="golden_bokeh_rays",
                color_palette="gold",
                accent_color=self.color_palettes["gold"],
                bg_style="space",
                object_3d_type="gemstone_3d",
                asset_requirements={"gem_type": "yellow_sapphire", "radius": 240},
                topic_badge="PUKHRAJ REMEDY",
            )

        # Celestial Bodies (Saturn, Jupiter, Mars, etc.)
        if any(k in txt for k in ["saturn", "shani", "शनि"]):
            return VisualSceneSpec(
                visual_type="procedural_3d",
                primary_subject="Planet Saturn with Rings",
                secondary_subjects=["Celestial Ice Rings", "Deep Cosmos", "Karmic Discipline"],
                niche=self.niche_id,
                scene_description="Majestic 3D planet Saturn with concentric crystalline ice rings rotating in deep starry space",
                environment="deep_starfield_cosmos",
                camera_motion="orbit_clockwise",
                object_motion="axial_rotation",
                lighting="cinematic_chiaroscuro",
                particle_effects="stardust_nebula",
                color_palette="amber_gold",
                accent_color=self.color_palettes["amber"],
                bg_style="space",
                object_3d_type="saturn",
                asset_requirements={"radius": 240, "show_rings": True},
                topic_badge="SHANI SATURN",
            )
        if any(k in txt for k in ["jupiter", "guru", "बृहस्पति"]):
            return VisualSceneSpec(
                visual_type="procedural_3d",
                primary_subject="Planet Jupiter",
                secondary_subjects=["Atmospheric Storm Bands", "Great Red Spot", "Cosmic Wisdom"],
                niche=self.niche_id,
                scene_description="Colossal banded 3D planet Jupiter with swirling storm bands in cosmic orbit",
                environment="deep_starfield_cosmos",
                camera_motion="dolly_in",
                object_motion="axial_rotation",
                lighting="warm_golden",
                particle_effects="stardust_nebula",
                color_palette="gold",
                accent_color=self.color_palettes["gold"],
                bg_style="space",
                object_3d_type="jupiter",
                asset_requirements={"radius": 240},
                topic_badge="GURU JUPITER",
            )
        if any(k in txt for k in ["mars", "mangal", "मंगल"]):
            return VisualSceneSpec(
                visual_type="procedural_3d",
                primary_subject="Planet Mars",
                secondary_subjects=["Red Iron Dust", "Canyons", "Fiery Energy"],
                niche=self.niche_id,
                scene_description="3D rust-red planet Mars with dark basalt basins rotating in starry cosmos",
                environment="deep_starfield_cosmos",
                camera_motion="tracking_pan",
                object_motion="axial_rotation",
                lighting="cinematic_chiaroscuro",
                particle_effects="stardust_nebula",
                color_palette="crimson",
                accent_color=self.color_palettes["crimson"],
                bg_style="space",
                object_3d_type="mars",
                asset_requirements={"radius": 240},
                topic_badge="MANGAL MARS",
            )

        # Kundli House Chart
        if any(k in txt for k in ["kundli", "birth chart", "कुंडली", "house", "भाव", "लग्न", "10th", "7th", "8th"]):
            from app.video.kundli_chart_generator import KundliChartGenerator
            h_num, _ = KundliChartGenerator.extract_house_and_planet(txt)
            target_house = h_num or (10 if "career" in txt else 7 if "marriage" in txt else 8)
            return VisualSceneSpec(
                visual_type="procedural_3d",
                primary_subject=f"Vedic Kundli Chart House {target_house}",
                secondary_subjects=["Diamond Grid", "Sanskrit Numerals", "Golden Aura"],
                niche=self.niche_id,
                scene_description=f"3D floating tilted North Indian Vedic Kundali chart highlighting House {target_house} with pulsing golden light",
                environment="sacred_vedic_chamber",
                camera_motion="floating_drift",
                object_motion="floating_pulse",
                lighting="warm_golden",
                particle_effects="golden_bokeh_rays",
                color_palette="gold_black",
                accent_color=self.color_palettes["gold"],
                bg_style="space",
                object_3d_type="kundli_chart_3d",
                asset_requirements={"highlight_house": target_house, "size": 480},
                topic_badge=f"HOUSE {target_house} SECRET",
            )

        # Sacred Yantra / Karmic Vortex
        if any(k in txt for k in ["yantra", "mandala", "यंत्र", "geometry"]):
            return VisualSceneSpec(
                visual_type="procedural_3d",
                primary_subject="Sacred Sri Yantra Mandala",
                secondary_subjects=["Interlocking Triangles", "Golden Lotus Petals", "Radiating Rays"],
                niche=self.niche_id,
                scene_description="Sacred 3D Sri Yantra mandala rotating with divine radiating golden particle rays",
                environment="sacred_vedic_chamber",
                camera_motion="orbit_clockwise",
                object_motion="axial_rotation",
                lighting="warm_golden",
                particle_effects="golden_bokeh_rays",
                color_palette="gold",
                accent_color=self.color_palettes["gold"],
                bg_style="space",
                object_3d_type="sacred_yantra_3d",
                asset_requirements={"radius": 260},
                topic_badge="SACRED YANTRA",
            )

        return self.get_fallback_visual(scene_dict, topic, scene_idx, total_scenes)

    def get_fallback_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        """Astrology-appropriate fallback: Kundli or Astrologer Study desk (never unrelated)."""
        if scene_idx == total_scenes - 1:
            return VisualSceneSpec(
                visual_type="photographic_motion",
                primary_subject="Astrologer Consultation Study",
                secondary_subjects=["Authentic Parchment Scroll", "Brass Reading Lamp"],
                niche=self.niche_id,
                scene_description="Warm Vedic astrologer consultation desk with authentic parchment charts and brass reading lamp",
                environment="vedic_study_chamber",
                camera_motion="dolly_in",
                object_motion="floating_drift",
                lighting="warm_golden",
                particle_effects="golden_bokeh_rays",
                color_palette="amber_gold",
                accent_color=self.color_palettes["gold"],
                bg_style="space",
                topic_badge="SAVE • COMMENT",
            )
        return VisualSceneSpec(
            visual_type="procedural_3d",
            primary_subject="Vedic Kundli Chart",
            secondary_subjects=["Diamond Grid", "Vedic Houses"],
            niche=self.niche_id,
            scene_description="Authentic 3D tilted Vedic Kundali chart glowing with warm golden ambient light",
            environment="sacred_vedic_chamber",
            camera_motion="floating_drift",
            object_motion="floating_pulse",
            lighting="warm_golden",
            particle_effects="golden_bokeh_rays",
            color_palette="gold_black",
            accent_color=self.color_palettes["gold"],
            bg_style="space",
            object_3d_type="kundli_chart_3d",
            asset_requirements={"highlight_house": 1, "size": 480},
            topic_badge="VEDIC ASTROLOGY",
        )


# ---------------------------------------------------------------------------
# 2. TECHNOLOGY & ARTIFICIAL INTELLIGENCE ADAPTER
# ---------------------------------------------------------------------------
class TechnologyAIAdapter(BaseVisualAdapter):
    niche_id = "technology_ai"
    niche_name = "Technology & Artificial Intelligence"
    visual_vocabulary = [
        "ai", "artificial intelligence", "tech", "coding", "software", "developer", "robot",
        "cyber", "machine learning", "cloud", "algorithm", "python", "neural", "gpu", "llm", "api"
    ]
    motion_profiles = ["cyber_matrix_drift", "digital_snap_zoom", "neural_pulse", "holographic_rotate"]
    color_palettes = {
        "cyan": (0, 240, 255),
        "neon_blue": (6, 182, 212),
        "violet": (147, 51, 234),
        "matrix_green": (16, 185, 129),
        "dark_slate": (15, 23, 42),
    }
    supported_3d_objects = ["cyber_core", "neural_network_3d", "quantum_cube_3d", "data_stream_3d"]

    def resolve_scene_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        txt = f"{scene_dict.get('spoken_line', '')} {scene_dict.get('on_screen_text', '')} {topic}".lower()

        return VisualSceneSpec(
            visual_type="procedural_3d",
            primary_subject="3D Cybernetic AI Core",
            secondary_subjects=["Quantum Data Lattice", "Holographic Concentric Rings", "Neural Stream"],
            niche=self.niche_id,
            scene_description="High-tech glowing 3D cybernetic processing core rotating with floating binary code streams and cyan light beams",
            environment="futuristic_cyber_datacenter",
            camera_motion="dolly_in",
            object_motion="axial_rotation",
            lighting="neon_cyber",
            particle_effects="cyber_matrix_dust",
            color_palette="cyan_slate",
            accent_color=self.color_palettes["cyan"],
            bg_style="cyber",
            object_3d_type="cyber_core",
            asset_requirements={"radius": 240, "rings": True},
            topic_badge="AI ARCHITECTURE",
        )

    def get_fallback_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        """Tech-appropriate fallback: 3D Cyber Core with matrix particles (never Kundli)."""
        return VisualSceneSpec(
            visual_type="procedural_3d",
            primary_subject="3D Neural Matrix Node",
            secondary_subjects=["Digital Connectivity", "Glowing Circuit Pulses"],
            niche=self.niche_id,
            scene_description="Luminous 3D technological neural node pulsing with electric cyan data flows",
            environment="futuristic_cyber_datacenter",
            camera_motion="orbit_clockwise",
            object_motion="floating_pulse",
            lighting="neon_cyber",
            particle_effects="cyber_matrix_dust",
            color_palette="cyan_slate",
            accent_color=self.color_palettes["neon_blue"],
            bg_style="cyber",
            object_3d_type="cyber_core",
            asset_requirements={"radius": 240},
            topic_badge="TECH INSIGHT",
        )


# ---------------------------------------------------------------------------
# 3. FINANCE & INVESTING ADAPTER
# ---------------------------------------------------------------------------
class FinanceInvestingAdapter(BaseVisualAdapter):
    niche_id = "finance_investing"
    niche_name = "Finance & Investing"
    visual_vocabulary = [
        "money", "wealth", "invest", "stock", "crypto", "bitcoin", "btc", "eth", "trading",
        "passive income", "portfolio", "cash", "compound interest", "rich", "market", "gold"
    ]
    motion_profiles = ["upward_market_trend", "coin_spin", "sovereign_dolly", "ledger_sweep"]
    color_palettes = {
        "gold": (255, 215, 0),
        "emerald_green": (16, 185, 129),
        "obsidian": (15, 23, 42),
        "champagne": (250, 204, 21),
    }
    supported_3d_objects = ["crypto_coin", "gold_bar_3d", "candlestick_chart_3d", "bull_market_3d"]

    def resolve_scene_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        return VisualSceneSpec(
            visual_type="procedural_3d",
            primary_subject="3D Sovereign Gold Coin",
            secondary_subjects=["Embossed Currency Relief", "Floating Bokeh", "Luxury Rim Light"],
            niche=self.niche_id,
            scene_description="Heavy 3D minted gold sovereign coin levitating and spinning with metallic luster and warm golden bokeh",
            environment="luxury_wealth_vault",
            camera_motion="orbit_clockwise",
            object_motion="axial_rotation",
            lighting="warm_golden",
            particle_effects="golden_bokeh_rays",
            color_palette="gold_obsidian",
            accent_color=self.color_palettes["gold"],
            bg_style="crypto",
            object_3d_type="crypto_coin",
            asset_requirements={"radius": 240},
            topic_badge="WEALTH CODE",
        )

    def get_fallback_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        """Finance-appropriate fallback: 3D Gold coin or candlestick trend (never Kundli)."""
        return self.resolve_scene_visual(scene_dict, topic, scene_idx, total_scenes)


# ---------------------------------------------------------------------------
# 4. HEALTH & SCIENCE ADAPTER
# ---------------------------------------------------------------------------
class HealthScienceAdapter(BaseVisualAdapter):
    niche_id = "health_science"
    niche_name = "Health & Science"
    visual_vocabulary = [
        "science", "biology", "dna", "genetics", "health", "longevity", "biohack", "cells",
        "molecules", "medicine", "brain", "synapse", "nervous system", "heart", "biochemistry"
    ]
    motion_profiles = ["helical_twist", "microscopic_zoom", "bioluminescent_drift", "cellular_pulse"]
    color_palettes = {
        "emerald_bio": (16, 185, 129),
        "cyan_lab": (6, 182, 212),
        "deep_navy": (15, 23, 42),
        "clinical_white": (248, 250, 252),
    }
    supported_3d_objects = ["dna_helix", "molecule_3d", "brain_synapse_3d", "cellular_sphere_3d"]

    def resolve_scene_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        return VisualSceneSpec(
            visual_type="procedural_3d",
            primary_subject="3D DNA Double Helix",
            secondary_subjects=["Nucleotide Strands", "Bio-molecular Luminescence", "Cellular Particles"],
            niche=self.niche_id,
            scene_description="Glowing 3D rotating DNA double helix strand with illuminated nucleotide rungs in bio-luminescent cellular fluid",
            environment="microscopic_cellular_space",
            camera_motion="dolly_in",
            object_motion="axial_rotation",
            lighting="neon_cyber",
            particle_effects="cyber_matrix_dust",
            color_palette="emerald_cyan",
            accent_color=self.color_palettes["emerald_bio"],
            bg_style="cyber",
            object_3d_type="dna_helix",
            asset_requirements={"radius": 240},
            topic_badge="BIO-CODE",
        )

    def get_fallback_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        return self.resolve_scene_visual(scene_dict, topic, scene_idx, total_scenes)


# ---------------------------------------------------------------------------
# 5. FITNESS & BODYBUILDING ADAPTER
# ---------------------------------------------------------------------------
class FitnessBodybuildingAdapter(BaseVisualAdapter):
    niche_id = "fitness_bodybuilding"
    niche_name = "Fitness & Bodybuilding"
    visual_vocabulary = [
        "fitness", "bodybuilding", "gym", "workout", "muscle", "hypertrophy", "fat loss",
        "squat", "bench", "deadlift", "protein", "discipline", "gains", "strength", "athlete"
    ]
    motion_profiles = ["high_energy_push", "dynamic_tilt", "explosive_shake", "kinetic_drift"]
    color_palettes = {
        "hazard_yellow": (234, 179, 8),
        "chalk_white": (255, 255, 255),
        "crimson_red": (239, 68, 68),
        "matte_black": (17, 24, 39),
    }
    supported_3d_objects = ["dumbbell_3d", "kettlebell_3d", "protein_shaker_3d", "anatomical_muscle_3d"]

    def resolve_scene_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        return VisualSceneSpec(
            visual_type="procedural_3d",
            primary_subject="3D Heavy Hex Dumbbell",
            secondary_subjects=["Cast Iron Texture", "Knurled Steel Handle", "Chalk Dust Motes"],
            niche=self.niche_id,
            scene_description="Heavy 3D hexagonal cast-iron gym dumbbell levitating and rotating with sharp metallic highlights in dark gym lighting",
            environment="underground_iron_gym",
            camera_motion="dolly_in",
            object_motion="axial_rotation",
            lighting="cinematic_chiaroscuro",
            particle_effects="golden_bokeh_rays",
            color_palette="hazard_yellow_black",
            accent_color=self.color_palettes["hazard_yellow"],
            bg_style="crypto",
            object_3d_type="dumbbell_3d",
            asset_requirements={"radius": 240},
            topic_badge="IRON DISCIPLINE",
        )

    def get_fallback_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        return self.resolve_scene_visual(scene_dict, topic, scene_idx, total_scenes)


# ---------------------------------------------------------------------------
# 6. PSYCHOLOGY & MINDSET ADAPTER
# ---------------------------------------------------------------------------
class PsychologyMindsetAdapter(BaseVisualAdapter):
    niche_id = "psychology_mindset"
    niche_name = "Psychology & Mindset"
    visual_vocabulary = [
        "mindset", "psychology", "stoic", "stoicism", "focus", "discipline", "habits", "brain",
        "clarity", "anxiety", "calm", "wisdom", "meditation", "philosophy", "motivation"
    ]
    motion_profiles = ["contemplative_push", "prism_refraction", "deep_parallax", "tranquil_pan"]
    color_palettes = {
        "royal_purple": (168, 85, 247),
        "aurora_violet": (139, 92, 246),
        "pure_white": (255, 255, 255),
        "charcoal": (15, 23, 42),
    }
    supported_3d_objects = ["prism_orb", "stoic_bust_3d", "chess_king_3d", "labyrinth_3d"]

    def resolve_scene_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        return VisualSceneSpec(
            visual_type="procedural_3d",
            primary_subject="3D Spectral Refraction Prism",
            secondary_subjects=["Multi-color Caustics", "Refractive Geometric Facets", "Deep Stillness"],
            niche=self.niche_id,
            scene_description="3D translucent optical glass prism sphere refracting rainbow spectral beams against deep twilight void",
            environment="contemplative_sanctuary",
            camera_motion="floating_drift",
            object_motion="axial_rotation",
            lighting="cinematic_chiaroscuro",
            particle_effects="golden_bokeh_rays",
            color_palette="purple_charcoal",
            accent_color=self.color_palettes["royal_purple"],
            bg_style="space",
            object_3d_type="prism_orb",
            asset_requirements={"radius": 240},
            topic_badge="DEEP FOCUS",
        )

    def get_fallback_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        return self.resolve_scene_visual(scene_dict, topic, scene_idx, total_scenes)


# ---------------------------------------------------------------------------
# 7. EDUCATION & HISTORY ADAPTER
# ---------------------------------------------------------------------------
class EducationHistoryAdapter(BaseVisualAdapter):
    niche_id = "education_history"
    niche_name = "Education & History"
    visual_vocabulary = [
        "history", "ancient", "war", "empire", "emperor", "roman", "egyptian", "century",
        "civilization", "archaeology", "timeline", "monument", "king", "dynasty"
    ]
    motion_profiles = ["antiquarian_pan", "historical_crane", "dramatic_reveal", "globe_spin"]
    color_palettes = {
        "parchment_gold": (217, 119, 6),
        "terracotta": (180, 83, 9),
        "marble": (245, 245, 244),
        "sepia_dark": (28, 25, 23),
    }
    supported_3d_objects = ["vintage_globe_3d", "roman_pillar_3d", "ancient_scroll_3d"]

    def resolve_scene_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        return VisualSceneSpec(
            visual_type="procedural_3d",
            primary_subject="3D Antique Terrestrial Globe",
            secondary_subjects=["Brass Meridian Ring", "Engraved Continental Contours", "Aged Sepia Light"],
            niche=self.niche_id,
            scene_description="Vintage 3D brass-mounted terrestrial globe spinning with warm sepia archival illumination",
            environment="ancient_scholarly_library",
            camera_motion="orbit_clockwise",
            object_motion="axial_rotation",
            lighting="warm_golden",
            particle_effects="golden_bokeh_rays",
            color_palette="parchment_sepia",
            accent_color=self.color_palettes["parchment_gold"],
            bg_style="space",
            object_3d_type="vintage_globe_3d",
            asset_requirements={"radius": 240},
            topic_badge="HISTORICAL TRUTH",
        )

    def get_fallback_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        return self.resolve_scene_visual(scene_dict, topic, scene_idx, total_scenes)


# ---------------------------------------------------------------------------
# 8. BUSINESS & ENTREPRENEURSHIP ADAPTER
# ---------------------------------------------------------------------------
class BusinessEntrepreneurshipAdapter(BaseVisualAdapter):
    niche_id = "business_entrepreneurship"
    niche_name = "Business & Entrepreneurship"
    visual_vocabulary = [
        "business", "entrepreneur", "startup", "scale", "sales", "ceo", "company",
        "leadership", "growth", "revenue", "product", "marketing", "customer"
    ]
    motion_profiles = ["forward_momentum", "ascending_tilt", "executive_sweep", "metric_surge"]
    color_palettes = {
        "cobalt": (37, 99, 235),
        "emerald_growth": (16, 185, 129),
        "navy_executive": (15, 23, 42),
        "pure_white": (255, 255, 255),
    }
    supported_3d_objects = ["growth_arrow_3d", "startup_rocket_3d", "skyscraper_tower_3d"]

    def resolve_scene_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        return VisualSceneSpec(
            visual_type="procedural_3d",
            primary_subject="3D Ascending Growth Vector",
            secondary_subjects=["Exponential Curve", "Glowing Metrics", "Corporate Cobalt Horizon"],
            niche=self.niche_id,
            scene_description="3D geometric ascending growth arrow soaring upward with glowing data trail and sharp executive perspective",
            environment="modern_executive_boardroom",
            camera_motion="dolly_in",
            object_motion="floating_pulse",
            lighting="cinematic_chiaroscuro",
            particle_effects="golden_bokeh_rays",
            color_palette="cobalt_emerald",
            accent_color=self.color_palettes["cobalt"],
            bg_style="cyber",
            object_3d_type="growth_arrow_3d",
            asset_requirements={"radius": 240},
            topic_badge="GROWTH SHIFT",
        )

    def get_fallback_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        return self.resolve_scene_visual(scene_dict, topic, scene_idx, total_scenes)


# ---------------------------------------------------------------------------
# 9. GAMING & ENTERTAINMENT ADAPTER
# ---------------------------------------------------------------------------
class GamingEntertainmentAdapter(BaseVisualAdapter):
    niche_id = "gaming_entertainment"
    niche_name = "Gaming & Entertainment"
    visual_vocabulary = [
        "gaming", "game", "esports", "gamer", "rgb", "arcade", "playstation", "xbox",
        "pc master race", "fps", "streamer", "console", "gameplay", "boss fight"
    ]
    motion_profiles = ["whip_pan", "neon_pulse", "hyper_zoom", "rgb_spin"]
    color_palettes = {
        "magenta": (236, 72, 153),
        "ultraviolet": (139, 92, 246),
        "electric_cyan": (6, 182, 212),
        "toxic_green": (34, 197, 94),
    }
    supported_3d_objects = ["game_controller_3d", "poly_crystal_3d", "arcade_token_3d"]

    def resolve_scene_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        return VisualSceneSpec(
            visual_type="procedural_3d",
            primary_subject="3D Low-Poly Glowing Power Crystal",
            secondary_subjects=["RGB Chromatic Edges", "Neon Polygon Lattice", "Arcade Glitch Light"],
            niche=self.niche_id,
            scene_description="Futuristic 3D low-poly power crystal rotating with chromatic RGB edge glow in dark neon stadium",
            environment="neon_esports_arena",
            camera_motion="orbit_clockwise",
            object_motion="axial_rotation",
            lighting="neon_cyber",
            particle_effects="cyber_matrix_dust",
            color_palette="magenta_cyan",
            accent_color=self.color_palettes["magenta"],
            bg_style="cyber",
            object_3d_type="poly_crystal_3d",
            asset_requirements={"radius": 240},
            topic_badge="PRO GAMING",
        )

    def get_fallback_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        return self.resolve_scene_visual(scene_dict, topic, scene_idx, total_scenes)


# ---------------------------------------------------------------------------
# 10. CUSTOM USER-DEFINED & NEUTRAL ADAPTER
# ---------------------------------------------------------------------------
class CustomNeutralVisualAdapter(BaseVisualAdapter):
    niche_id = "custom_neutral"
    niche_name = "Custom & General Niche"
    visual_vocabulary = ["general", "insights", "knowledge", "facts", "tips"]
    motion_profiles = ["cinematic_dolly", "floating_geometry", "ambient_drift"]
    color_palettes = {
        "gold": (255, 215, 0),
        "slate": (148, 163, 184),
        "dark": (15, 23, 42),
    }
    supported_3d_objects = ["abstract_geometry_3d"]

    def resolve_scene_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        return VisualSceneSpec(
            visual_type="procedural_3d",
            primary_subject="3D Sacred Golden Polyhedron",
            secondary_subjects=["Rotating Icosahedron", "Ambient Floating Motes"],
            niche=self.niche_id,
            scene_description="Elegant 3D geometric golden polyhedron rotating smoothly with ambient lighting and subtle depth particles",
            environment="modern_studio_void",
            camera_motion="floating_drift",
            object_motion="axial_rotation",
            lighting="cinematic_chiaroscuro",
            particle_effects="golden_bokeh_rays",
            color_palette="gold_slate",
            accent_color=self.color_palettes["gold"],
            bg_style="space",
            object_3d_type="abstract_geometry_3d",
            asset_requirements={"radius": 240},
            topic_badge="KEY INSIGHT",
        )

    def get_fallback_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        return self.resolve_scene_visual(scene_dict, topic, scene_idx, total_scenes)


# ---------------------------------------------------------------------------
# NICHE VISUAL ADAPTER REGISTRY
# ---------------------------------------------------------------------------
class NicheVisualAdapterRegistry:
    """
    Central authoritative registry managing visual adapters across all niches.
    Provides automatic niche resolution and prevents cross-niche contamination.
    """
    _adapters: Dict[str, BaseVisualAdapter] = {}

    @classmethod
    def initialize(cls) -> None:
        """Register built-in niche visual adapters."""
        if cls._adapters:
            return
        adapters = [
            AstrologySpiritualityAdapter(),
            TechnologyAIAdapter(),
            FinanceInvestingAdapter(),
            HealthScienceAdapter(),
            FitnessBodybuildingAdapter(),
            PsychologyMindsetAdapter(),
            EducationHistoryAdapter(),
            BusinessEntrepreneurshipAdapter(),
            GamingEntertainmentAdapter(),
            CustomNeutralVisualAdapter(),
        ]
        for a in adapters:
            cls.register_adapter(a)

    @classmethod
    def list_niches(cls) -> List[str]:
        cls.initialize()
        return list(cls._adapters.keys())

    @classmethod
    def register_adapter(cls, adapter: BaseVisualAdapter) -> None:
        """Register a new or custom niche visual adapter."""
        cls._adapters[adapter.niche_id] = adapter
        logger.info(f"Registered visual adapter for niche: {adapter.niche_id} ({adapter.niche_name})")

    @classmethod
    def get_adapter(cls, niche_identifier: str = "") -> BaseVisualAdapter:
        """
        Resolves the appropriate visual adapter based on niche ID, alias, or keywords.
        Guarantees that an explicit non-astrology niche NEVER gets an astrology adapter.
        """
        cls.initialize()
        clean = (niche_identifier or "").strip().lower()

        # Direct ID match
        if clean in cls._adapters:
            return cls._adapters[clean]

        # Alias mapping
        alias_map = {
            "tech": "technology_ai",
            "ai": "technology_ai",
            "technology": "technology_ai",
            "coding": "technology_ai",
            "finance": "finance_investing",
            "investing": "finance_investing",
            "crypto": "finance_investing",
            "money": "finance_investing",
            "fitness": "fitness_bodybuilding",
            "gym": "fitness_bodybuilding",
            "bodybuilding": "fitness_bodybuilding",
            "health": "health_science",
            "science": "health_science",
            "biology": "health_science",
            "mindset": "psychology_mindset",
            "psychology": "psychology_mindset",
            "stoic": "psychology_mindset",
            "history": "education_history",
            "education": "education_history",
            "business": "business_entrepreneurship",
            "startup": "business_entrepreneurship",
            "gaming": "gaming_entertainment",
            "games": "gaming_entertainment",
            "astrology": "astrology_spirituality",
            "vedic": "astrology_spirituality",
            "spirituality": "astrology_spirituality",
        }
        for kw, target_id in alias_map.items():
            if kw in clean:
                return cls._adapters[target_id]

        # Unknown / Generic niche: default to neutral abstract adapter, NEVER astrology!
        return cls._adapters["custom_neutral"]
