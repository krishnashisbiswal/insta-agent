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
        motions = ["dolly_in", "orbit_clockwise", "tracking_pan", "floating_drift", "dolly_out"]
        cam_motion = motions[scene_idx % len(motions)]

        if scene_idx == total_scenes - 1:
            return VisualSceneSpec(
                visual_type="photographic_motion",
                primary_subject="Astrologer Consultation Study",
                secondary_subjects=["Authentic Parchment Scroll", "Brass Reading Lamp"],
                niche=self.niche_id,
                scene_description="Warm Vedic astrologer consultation desk with authentic parchment charts and brass reading lamp",
                environment="vedic_study_chamber",
                camera_motion=cam_motion,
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
            scene_description=f"Authentic 3D tilted Vedic Kundali chart glowing with warm golden ambient light - Phase {scene_idx + 1}",
            environment="sacred_vedic_chamber",
            camera_motion=cam_motion,
            object_motion="floating_pulse",
            lighting="warm_golden",
            particle_effects="golden_bokeh_rays",
            color_palette="gold_black",
            accent_color=self.color_palettes["gold"],
            bg_style="space",
            object_3d_type="kundli_chart_3d",
            asset_requirements={"highlight_house": 1, "size": 480},
            topic_badge=f"VEDIC INSIGHT {scene_idx + 1}",
        )


# ---------------------------------------------------------------------------
# 2. TECHNOLOGY & ARTIFICIAL INTELLIGENCE ADAPTER
# ---------------------------------------------------------------------------
class TechnologyAIAdapter(BaseVisualAdapter):
    niche_id = "technology_ai"
    niche_name = "Technology & Artificial Intelligence"
    visual_vocabulary = [
        "ai", "artificial intelligence", "tech", "coding", "software", "developer", "robot",
        "cyber", "machine learning", "cloud", "algorithm", "python", "neural", "gpu", "llm", "api",
        "quantum", "data", "stream", "pipeline", "microservices", "kubernetes", "network"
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
        txt = f"{scene_dict.get('spoken_line', '')} {scene_dict.get('on_screen_text', '')} {scene_dict.get('visual_description', '')} {topic}".lower()

        # Multi-subject detection across tech domains
        detected_objects = []
        if any(k in txt for k in ["neural", "deep learning", "transformer", "llm", "gpt", "model", "weights", "layer", "embedding"]):
            detected_objects.append(("neural_network_3d", "3D Multilayer Neural Network Core", ["Synaptic Weight Connections", "Luminous Input Nodes", "Deep Tensor Stream"]))
        if any(k in txt for k in ["quantum", "qubit", "superposition", "encryption", "cryptography", "entanglement", "lattice"]):
            detected_objects.append(("quantum_cube_3d", "3D Quantum Computing Qubit Lattice", ["Superposition Wavefronts", "Crystalline Cryo-Grid", "Subatomic Particles"]))
        if any(k in txt for k in ["data", "stream", "pipeline", "microservice", "cloud", "kafka", "traffic", "throughput", "cluster", "distributed"]):
            detected_objects.append(("data_stream_3d", "3D Real-Time Data Pipeline Stream", ["Packet Acceleration Ring", "Microservice Nodes", "High-Throughput Bus"]))
        if any(k in txt for k in ["ai", "algorithm", "robot", "software", "code", "coding", "developer", "automation", "tech", "gpu", "server", "python", "framework"]):
            detected_objects.append(("cyber_core", "3D Cybernetic AI Processing Core", ["Floating Logic Matrix", "Holographic Concentric Rings", "Cyan Bus"]))

        # Progressive camera motion across scenes
        camera_motions = ["dolly_in", "orbit_clockwise", "tracking_pan", "floating_drift", "dolly_out"]
        cam_motion = camera_motions[scene_idx % len(camera_motions)]

        # Dynamic lighting and particle styles per scene
        lighting_styles = ["neon_cyber", "cinematic_chiaroscuro", "neon_cyber", "clean_studio", "neon_cyber"]
        lighting_style = lighting_styles[scene_idx % len(lighting_styles)]

        particle_styles = ["cyber_matrix_dust", "golden_bokeh_rays", "cyber_matrix_dust", "stardust_nebula", "cyber_matrix_dust"]
        particle_style = particle_styles[scene_idx % len(particle_styles)]

        if detected_objects:
            selected_idx = scene_idx % len(detected_objects)
            primary_obj_type, primary_subj, base_secondaries = detected_objects[selected_idx]
            secondaries = list(base_secondaries)
            for idx, (other_type, other_subj, _) in enumerate(detected_objects):
                if idx != selected_idx and other_subj not in secondaries:
                    secondaries.append(other_subj)
            scene_desc = (
                f"High-tech glowing {primary_subj} executing {cam_motion} motion with illuminated data pulses, "
                f"accompanied by {', '.join(secondaries[:2])} in a cyber environment - Phase {scene_idx + 1}"
            )
        else:
            # Diverse cyclical selection when no explicit keyword matches
            cycle_idx = scene_idx % len(self.supported_3d_objects)
            fallback_specs = [
                ("cyber_core", "3D Cybernetic AI Processing Core", ["Holographic Logic Rings", "Matrix Data Stream"]),
                ("neural_network_3d", "3D Multilayer Neural Network Core", ["Synaptic Pathways", "Activated Node Grid"]),
                ("quantum_cube_3d", "3D Quantum Computing Qubit Lattice", ["Cryo-Chamber Lattice", "Quantum Particle Motes"]),
                ("data_stream_3d", "3D Kinetic High-Speed Data Stream Core", ["High-Throughput Bus", "Server Cluster Gateway"]),
            ]
            primary_obj_type, primary_subj, secondaries = fallback_specs[cycle_idx]
            scene_desc = f"Luminous {primary_subj} executing dynamic kinetic {cam_motion} movement with {', '.join(secondaries)} in high-tech datacenter - Phase {scene_idx + 1}"

        badges = ["AI ARCHITECTURE", "TECH INSIGHT", "NEURAL CODE", "QUANTUM LOGIC", "SYSTEM OPTIMIZED"]
        badge = badges[scene_idx % len(badges)]

        return VisualSceneSpec(
            visual_type="procedural_3d",
            primary_subject=primary_subj,
            secondary_subjects=secondaries,
            niche=self.niche_id,
            scene_description=scene_desc,
            environment="futuristic_cyber_datacenter",
            camera_motion=cam_motion,
            object_motion="axial_rotation" if scene_idx % 2 == 0 else "floating_pulse",
            lighting=lighting_style,
            particle_effects=particle_style,
            color_palette="cyan_slate",
            accent_color=self.color_palettes["cyan"] if scene_idx % 2 == 0 else self.color_palettes["neon_blue"],
            bg_style="cyber",
            object_3d_type=primary_obj_type,
            asset_requirements={"radius": 240, "rings": True},
            topic_badge=badge,
        )

    def get_fallback_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        """Tech-appropriate fallback: 3D Cyber Core with matrix particles (never Kundli)."""
        return self.resolve_scene_visual(scene_dict, topic, scene_idx, total_scenes)


# ---------------------------------------------------------------------------
# 3. FINANCE & INVESTING ADAPTER
# ---------------------------------------------------------------------------
class FinanceInvestingAdapter(BaseVisualAdapter):
    niche_id = "finance_investing"
    niche_name = "Finance & Investing"
    visual_vocabulary = [
        "money", "wealth", "invest", "stock", "crypto", "bitcoin", "btc", "eth", "trading",
        "passive income", "portfolio", "cash", "compound interest", "rich", "market", "gold",
        "candlestick", "bull", "bear", "dividends", "capital", "yield", "assets"
    ]
    motion_profiles = ["upward_market_trend", "coin_spin", "sovereign_dolly", "ledger_sweep"]
    color_palettes = {
        "gold": (255, 215, 0),
        "emerald_green": (16, 185, 129),
        "obsidian": (15, 23, 42),
        "champagne": (250, 204, 21),
    }
    supported_3d_objects = ["crypto_coin", "gold_bar_3d", "candlestick_chart_3d", "bull_market_3d", "growth_arrow_3d"]

    def resolve_scene_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        txt = f"{scene_dict.get('spoken_line', '')} {scene_dict.get('on_screen_text', '')} {scene_dict.get('visual_description', '')} {topic}".lower()

        detected_objects = []
        if any(k in txt for k in ["bull", "rally", "market", "stock", "shares", "equity", "breakout"]):
            detected_objects.append(("bull_market_3d", "3D Charging Bull Market Sculpture", ["Upward Momentum Vectors", "Ascending Green Tickers", "Polished Bronze Sheen"]))
        if any(k in txt for k in ["candle", "candlestick", "chart", "technical analysis", "price", "volatility", "support", "resistance"]):
            detected_objects.append(("candlestick_chart_3d", "3D Volumetric Candlestick Trading Grid", ["Floating Order Books", "Dynamic Volume Bars", "Golden Liquidity Trendline"]))
        if any(k in txt for k in ["gold", "bullion", "reserve", "commodity", "precious metal", "safe haven"]):
            detected_objects.append(("gold_bar_3d", "3D Solid Gold Bullion Ingot", ["Hallmark Stamp Relief", "Warm Specular Glint", "Obsidian Vault Floor"]))
        if any(k in txt for k in ["growth", "compound", "compounding", "passive income", "roi", "yield", "dividend", "scale", "wealth"]):
            detected_objects.append(("growth_arrow_3d", "3D Exponential Compound Growth Arrow", ["Kinetic Trajectory Curve", "Percentage Multiplier Rings", "Golden Prosperity Particles"]))
        if any(k in txt for k in ["crypto", "bitcoin", "btc", "eth", "ethereum", "web3", "defi", "token", "coin", "blockchain", "wallet"]):
            detected_objects.append(("crypto_coin", "3D Sovereign Minted Gold Crypto Coin", ["Cryptographic Cipher Rim", "Embossed Blockchain Symbol", "Floating Bokeh Motes"]))

        camera_motions = ["orbit_clockwise", "dolly_in", "tracking_pan", "floating_drift", "dolly_out"]
        cam_motion = camera_motions[scene_idx % len(camera_motions)]

        if detected_objects:
            selected_idx = scene_idx % len(detected_objects)
            primary_obj_type, primary_subj, base_secondaries = detected_objects[selected_idx]
            secondaries = list(base_secondaries)
            for idx, (other_type, other_subj, _) in enumerate(detected_objects):
                if idx != selected_idx and other_subj not in secondaries:
                    secondaries.append(other_subj)
            scene_desc = f"Lustrous {primary_subj} levitating with metallic reflections via {cam_motion}, framed by {', '.join(secondaries[:2])} in a wealth vault setting - Phase {scene_idx + 1}"
        else:
            cycle_idx = scene_idx % len(self.supported_3d_objects)
            fallback_specs = [
                ("crypto_coin", "3D Sovereign Minted Gold Crypto Coin", ["Embossed Currency Relief", "Floating Golden Bokeh"]),
                ("growth_arrow_3d", "3D Exponential Compound Growth Arrow", ["Kinetic Trajectory Line", "Percentage Gain Rings"]),
                ("candlestick_chart_3d", "3D Volumetric Candlestick Trading Grid", ["Illuminated Green Wicks", "Market Volume Depth"]),
                ("gold_bar_3d", "3D Solid Gold Bullion Ingot", ["999.9 Fine Gold Stamp", "Obsidian Mirror Reflection"]),
                ("bull_market_3d", "3D Charging Bull Market Sculpture", ["Bronze Power Stance", "Ascending Value Horizon"]),
            ]
            primary_obj_type, primary_subj, secondaries = fallback_specs[cycle_idx]
            scene_desc = f"Authoritative {primary_subj} rotating smoothly via {cam_motion} with {', '.join(secondaries)} against luxury obsidian backdrop - Phase {scene_idx + 1}"

        badges = ["WEALTH CODE", "MARKET SURGE", "COMPOUND POWER", "GOLD RESERVE", "FINANCIAL FREEDOM"]
        badge = badges[scene_idx % len(badges)]

        return VisualSceneSpec(
            visual_type="procedural_3d",
            primary_subject=primary_subj,
            secondary_subjects=secondaries,
            niche=self.niche_id,
            scene_description=scene_desc,
            environment="luxury_wealth_vault",
            camera_motion=cam_motion,
            object_motion="axial_rotation" if scene_idx % 2 == 0 else "floating_pulse",
            lighting="warm_golden" if scene_idx % 2 == 0 else "cinematic_chiaroscuro",
            particle_effects="golden_bokeh_rays",
            color_palette="gold_obsidian",
            accent_color=self.color_palettes["gold"] if scene_idx % 2 == 0 else self.color_palettes["emerald_green"],
            bg_style="crypto",
            object_3d_type=primary_obj_type,
            asset_requirements={"radius": 240},
            topic_badge=badge,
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
        txt = f"{scene_dict.get('spoken_line', '')} {scene_dict.get('on_screen_text', '')} {scene_dict.get('visual_description', '')} {topic}".lower()

        detected_objects = []
        if any(k in txt for k in ["brain", "synapse", "neural", "neuro", "cognition", "mental", "memory", "focus", "nervous system"]):
            detected_objects.append(("brain_synapse_3d", "3D Neuro-Synaptic Brain Network", ["Neurotransmitter Pulses", "Synaptic Cleft Radiance", "Axonal Myelin Pathways"]))
        if any(k in txt for k in ["cell", "cellular", "mitochondria", "senescence", "aging", "organ", "tissue", "biology", "vitality", "immunity"]):
            detected_objects.append(("cellular_sphere_3d", "3D Bioluminescent Living Cell Structure", ["Mitochondrial Energy Organelles", "Semi-Permeable Membrane", "Cytoplasmic Cytoskeleton"]))
        if any(k in txt for k in ["molecule", "chemical", "compound", "supplement", "medicine", "biochemistry", "ligand", "protein structure", "drug"]):
            detected_objects.append(("molecule_3d", "3D Complex Molecular Orbital Lattice", ["Covalent Bond Vectors", "Atomic Valence Spheres", "Bio-active Pharmacophore"]))
        if any(k in txt for k in ["dna", "helix", "gene", "genetics", "crispr", "sequencing", "rna", "longevity", "biohack", "nucleotide"]):
            detected_objects.append(("dna_helix", "3D Double Helix Genetic Strand", ["Nucleotide Base Pairs", "Phosphodiester Backbone", "Bioluminescent Cellular Fluid"]))

        camera_motions = ["dolly_in", "floating_drift", "orbit_clockwise", "tracking_pan", "dolly_out"]
        cam_motion = camera_motions[scene_idx % len(camera_motions)]

        if detected_objects:
            selected_idx = scene_idx % len(detected_objects)
            primary_obj_type, primary_subj, base_secondaries = detected_objects[selected_idx]
            secondaries = list(base_secondaries)
            for idx, (other_type, other_subj, _) in enumerate(detected_objects):
                if idx != selected_idx and other_subj not in secondaries:
                    secondaries.append(other_subj)
            scene_desc = f"Bioluminescent {primary_subj} pulsating with organic vitality via {cam_motion}, supported by {', '.join(secondaries[:2])} in micro-biological space - Phase {scene_idx + 1}"
        else:
            cycle_idx = scene_idx % len(self.supported_3d_objects)
            fallback_specs = [
                ("dna_helix", "3D Double Helix Genetic Strand", ["Illuminated Nucleotide Rungs", "Biochemical Fluid"]),
                ("brain_synapse_3d", "3D Neuro-Synaptic Brain Network", ["Electric Synapse Sparks", "Cognitive Neural Flow"]),
                ("cellular_sphere_3d", "3D Bioluminescent Living Cell Structure", ["Active Mitochondria", "Glowing Cellular Wall"]),
                ("molecule_3d", "3D Complex Molecular Orbital Lattice", ["Resonance Bond Lines", "Atomic Electron Shells"]),
            ]
            primary_obj_type, primary_subj, secondaries = fallback_specs[cycle_idx]
            scene_desc = f"Intricate {primary_subj} rotating in scientific focus via {cam_motion} with {', '.join(secondaries)} - Phase {scene_idx + 1}"

        badges = ["BIO-CODE", "NEURO FOCUS", "CELLULAR HEALTH", "GENETIC TRUTH", "VITALITY OPTIMIZED"]
        badge = badges[scene_idx % len(badges)]

        return VisualSceneSpec(
            visual_type="procedural_3d",
            primary_subject=primary_subj,
            secondary_subjects=secondaries,
            niche=self.niche_id,
            scene_description=scene_desc,
            environment="microscopic_cellular_space",
            camera_motion=cam_motion,
            object_motion="axial_rotation" if scene_idx % 2 == 0 else "floating_pulse",
            lighting="neon_cyber" if scene_idx % 2 == 0 else "cinematic_chiaroscuro",
            particle_effects="cyber_matrix_dust",
            color_palette="emerald_cyan",
            accent_color=self.color_palettes["emerald_bio"] if scene_idx % 2 == 0 else self.color_palettes["cyan_lab"],
            bg_style="cyber",
            object_3d_type=primary_obj_type,
            asset_requirements={"radius": 240},
            topic_badge=badge,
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
        "squat", "bench", "deadlift", "protein", "discipline", "gains", "strength", "athlete",
        "kettlebell", "reps", "sets", "creatine", "pump", "training", "overload"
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
        txt = f"{scene_dict.get('spoken_line', '')} {scene_dict.get('on_screen_text', '')} {scene_dict.get('visual_description', '')} {topic}".lower()

        detected_objects = []
        if any(k in txt for k in ["kettlebell", "swing", "functional", "crossfit", "conditioning", "hiit"]):
            detected_objects.append(("kettlebell_3d", "3D Cast-Iron Kettlebell Core", ["Chalk Grip Texture", "Grounding Plate", "Kinetic Power Wave"]))
        if any(k in txt for k in ["protein", "shaker", "nutrition", "supplement", "creatine", "whey", "diet", "macros", "hydration"]):
            detected_objects.append(("protein_shaker_3d", "3D High-Performance Shaker Bottle", ["Measurement Gauge Marks", "Fluid Vortex Motion", "Nutritional Powder Swirl"]))
        if any(k in txt for k in ["muscle", "anatomy", "hypertrophy", "fibers", "pump", "bicep", "chest", "back", "legs", "quads"]):
            detected_objects.append(("anatomical_muscle_3d", "3D Kinetic Anatomical Muscle Fiber Core", ["Striated Myofibril Bundles", "Vascular Oxygen Glow", "Bio-mechanical Tension Lines"]))
        if any(k in txt for k in ["dumbbell", "bench", "deadlift", "squat", "lifting", "weights", "gym", "workout", "strength", "overload"]):
            detected_objects.append(("dumbbell_3d", "3D Hexagonal Cast-Iron Dumbbell", ["Knurled Chrome Steel Grip", "Embossed Weight Numbering", "Chalk Powder Motes"]))

        camera_motions = ["dolly_in", "orbit_clockwise", "tracking_pan", "floating_drift", "dolly_out"]
        cam_motion = camera_motions[scene_idx % len(camera_motions)]

        if detected_objects:
            selected_idx = scene_idx % len(detected_objects)
            primary_obj_type, primary_subj, base_secondaries = detected_objects[selected_idx]
            secondaries = list(base_secondaries)
            for idx, (other_type, other_subj, _) in enumerate(detected_objects):
                if idx != selected_idx and other_subj not in secondaries:
                    secondaries.append(other_subj)
            scene_desc = f"Heavy 3D {primary_subj} levitating and moving via {cam_motion} with sharp metallic reflections, accompanied by {', '.join(secondaries[:2])} in an atmospheric iron gym - Phase {scene_idx + 1}"
        else:
            cycle_idx = scene_idx % len(self.supported_3d_objects)
            fallback_specs = [
                ("dumbbell_3d", "3D Hexagonal Cast-Iron Dumbbell", ["Chalk Dust Motes", "Knurled Steel Handle"]),
                ("anatomical_muscle_3d", "3D Kinetic Anatomical Muscle Fiber Core", ["Striated Muscle Strands", "Oxygen Flow Glow"]),
                ("kettlebell_3d", "3D Cast-Iron Kettlebell Core", ["Iron Surface Texture", "Dynamic Power Arc"]),
                ("protein_shaker_3d", "3D High-Performance Shaker Bottle", ["Stainless Steel Whisk", "Protein Powder Vortex"]),
            ]
            primary_obj_type, primary_subj, secondaries = fallback_specs[cycle_idx]
            scene_desc = f"Powerful {primary_subj} rotating via {cam_motion} with {', '.join(secondaries)} under dramatic athletic rim lighting - Phase {scene_idx + 1}"

        badges = ["IRON DISCIPLINE", "HYPERTROPHY", "STRENGTH PEAK", "RECOVERY CODE", "UNSTOPPABLE DRIVE"]
        badge = badges[scene_idx % len(badges)]

        return VisualSceneSpec(
            visual_type="procedural_3d",
            primary_subject=primary_subj,
            secondary_subjects=secondaries,
            niche=self.niche_id,
            scene_description=scene_desc,
            environment="underground_iron_gym",
            camera_motion=cam_motion,
            object_motion="axial_rotation" if scene_idx % 2 == 0 else "floating_pulse",
            lighting="cinematic_chiaroscuro" if scene_idx % 2 == 0 else "warm_golden",
            particle_effects="golden_bokeh_rays",
            color_palette="hazard_yellow_black",
            accent_color=self.color_palettes["hazard_yellow"] if scene_idx % 2 == 0 else self.color_palettes["crimson_red"],
            bg_style="athletic",
            object_3d_type=primary_obj_type,
            asset_requirements={"radius": 240},
            topic_badge=badge,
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
        "clarity", "anxiety", "calm", "wisdom", "meditation", "philosophy", "motivation",
        "habits", "dilemma", "resilience", "decision", "mind", "subconscious"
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
        txt = f"{scene_dict.get('spoken_line', '')} {scene_dict.get('on_screen_text', '')} {scene_dict.get('visual_description', '')} {topic}".lower()

        detected_objects = []
        if any(k in txt for k in ["stoic", "philosophy", "marcus aurelius", "seneca", "bust", "marble", "virtue", "calm", "resilience"]):
            detected_objects.append(("stoic_bust_3d", "3D Classical Marble Stoic Philosopher Bust", ["Carved Drapery Folds", "Subtle Chiaroscuro Shadow", "Timeless Granite Plinth"]))
        if any(k in txt for k in ["chess", "strategy", "tactics", "king", "queen", "decision", "mastery", "checkmate", "foresight", "plan"]):
            detected_objects.append(("chess_king_3d", "3D Carved Weighted Chess King", ["Felted Base Edge", "Geometric Checkered Board Grid", "Overhead Spotlight Rim"]))
        if any(k in txt for k in ["maze", "labyrinth", "subconscious", "habit", "complex", "internal", "struggle", "dilemma", "depth"]):
            detected_objects.append(("labyrinth_3d", "3D Concentric Intricate Labyrinth Orb", ["Concentric Pathway Grooves", "Center Illuminating Beacon", "Philosophical Shadow Contrast"]))
        if any(k in txt for k in ["mindset", "focus", "prism", "refraction", "clarity", "meditation", "perception", "awareness", "thought"]):
            detected_objects.append(("prism_orb", "3D Spectral Refraction Prism Orb", ["Multi-color Caustics", "Refractive Geometric Facets", "Deep Stillness"]))

        camera_motions = ["floating_drift", "dolly_in", "orbit_clockwise", "tracking_pan", "dolly_out"]
        cam_motion = camera_motions[scene_idx % len(camera_motions)]

        if detected_objects:
            selected_idx = scene_idx % len(detected_objects)
            primary_obj_type, primary_subj, base_secondaries = detected_objects[selected_idx]
            secondaries = list(base_secondaries)
            for idx, (other_type, other_subj, _) in enumerate(detected_objects):
                if idx != selected_idx and other_subj not in secondaries:
                    secondaries.append(other_subj)
            scene_desc = f"Introspective {primary_subj} rotating in contemplative space via {cam_motion}, framed by {', '.join(secondaries[:2])} - Phase {scene_idx + 1}"
        else:
            cycle_idx = scene_idx % len(self.supported_3d_objects)
            fallback_specs = [
                ("prism_orb", "3D Spectral Refraction Prism Orb", ["Refractive Rainbow Caustics", "Optical Glass Facets"]),
                ("stoic_bust_3d", "3D Classical Marble Stoic Philosopher Bust", ["Carved Marble Features", "Atmospheric Side Shadow"]),
                ("chess_king_3d", "3D Carved Weighted Chess King", ["Polished Wood Sheen", "Dramatic Spotlight Beam"]),
                ("labyrinth_3d", "3D Concentric Intricate Labyrinth Orb", ["Intricate Geometric Mazes", "Glowing Core Center"]),
            ]
            primary_obj_type, primary_subj, secondaries = fallback_specs[cycle_idx]
            scene_desc = f"Mystic {primary_subj} suspended in twilight void via {cam_motion} with {', '.join(secondaries)} - Phase {scene_idx + 1}"

        badges = ["DEEP FOCUS", "STOIC MASTERY", "TACTICAL SHIFT", "INNER CALM", "CLEAR THINKING"]
        badge = badges[scene_idx % len(badges)]

        return VisualSceneSpec(
            visual_type="procedural_3d",
            primary_subject=primary_subj,
            secondary_subjects=secondaries,
            niche=self.niche_id,
            scene_description=scene_desc,
            environment="contemplative_sanctuary",
            camera_motion=cam_motion,
            object_motion="axial_rotation" if scene_idx % 2 == 0 else "floating_pulse",
            lighting="cinematic_chiaroscuro",
            particle_effects="golden_bokeh_rays",
            color_palette="purple_charcoal",
            accent_color=self.color_palettes["royal_purple"] if scene_idx % 2 == 0 else self.color_palettes["aurora_violet"],
            bg_style="space",
            object_3d_type=primary_obj_type,
            asset_requirements={"radius": 240},
            topic_badge=badge,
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
        "civilization", "archaeology", "timeline", "monument", "king", "dynasty",
        "pillar", "scroll", "parchment", "globe", "treaty", "library", "maps"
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
        txt = f"{scene_dict.get('spoken_line', '')} {scene_dict.get('on_screen_text', '')} {scene_dict.get('visual_description', '')} {topic}".lower()

        detected_objects = []
        if any(k in txt for k in ["roman", "pillar", "column", "architecture", "rome", "greece", "empire", "ruins", "monument"]):
            detected_objects.append(("roman_pillar_3d", "3D Classical Fluted Roman Ionic Column", ["Engraved Ionic Capital Volutes", "Weathered Travertine Marble", "Classical Sunbeams"]))
        if any(k in txt for k in ["scroll", "parchment", "manuscript", "treaty", "constitution", "library", "document", "text"]):
            detected_objects.append(("ancient_scroll_3d", "3D Ancient Rolled Parchment Scroll", ["Wax Seal Stamp", "Calligraphic Text Fragments", "Aged Sepia Edges"]))
        if any(k in txt for k in ["globe", "world", "geography", "history", "civilization", "earth", "maps", "cartography", "nations"]):
            detected_objects.append(("vintage_globe_3d", "3D Antique Terrestrial Globe", ["Brass Meridian Ring", "Engraved Continental Contours", "Aged Sepia Archival Light"]))

        camera_motions = ["orbit_clockwise", "dolly_in", "floating_drift", "tracking_pan", "dolly_out"]
        cam_motion = camera_motions[scene_idx % len(camera_motions)]

        if detected_objects:
            selected_idx = scene_idx % len(detected_objects)
            primary_obj_type, primary_subj, base_secondaries = detected_objects[selected_idx]
            secondaries = list(base_secondaries)
            for idx, (other_type, other_subj, _) in enumerate(detected_objects):
                if idx != selected_idx and other_subj not in secondaries:
                    secondaries.append(other_subj)
            scene_desc = f"Historic 3D {primary_subj} illuminated with archival warm sepia light via {cam_motion}, accompanied by {', '.join(secondaries[:2])} in scholarly library - Phase {scene_idx + 1}"
        else:
            cycle_idx = scene_idx % len(self.supported_3d_objects)
            fallback_specs = [
                ("vintage_globe_3d", "3D Antique Terrestrial Globe", ["Brass Meridian Ring", "Engraved Continental Contours"]),
                ("roman_pillar_3d", "3D Classical Fluted Roman Ionic Column", ["Weathered Marble Fluting", "Historical Warm Sunbeams"]),
                ("ancient_scroll_3d", "3D Ancient Rolled Parchment Scroll", ["Wax Seal Stamp", "Historical Ink Calligraphy"]),
            ]
            primary_obj_type, primary_subj, secondaries = fallback_specs[cycle_idx]
            scene_desc = f"Archival {primary_subj} rotating via {cam_motion} with {', '.join(secondaries)} under warm scholarly library illumination - Phase {scene_idx + 1}"

        badges = ["HISTORICAL TRUTH", "ANCIENT WISDOM", "EMPIRE CODE", "DISCOVERY", "TIMELESS LESSON"]
        badge = badges[scene_idx % len(badges)]

        return VisualSceneSpec(
            visual_type="procedural_3d",
            primary_subject=primary_subj,
            secondary_subjects=secondaries,
            niche=self.niche_id,
            scene_description=scene_desc,
            environment="ancient_scholarly_library",
            camera_motion=cam_motion,
            object_motion="axial_rotation" if scene_idx % 2 == 0 else "floating_pulse",
            lighting="warm_golden",
            particle_effects="golden_bokeh_rays",
            color_palette="parchment_sepia",
            accent_color=self.color_palettes["parchment_gold"],
            bg_style="space",
            object_3d_type=primary_obj_type,
            asset_requirements={"radius": 240},
            topic_badge=badge,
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
        "leadership", "growth", "revenue", "product", "marketing", "customer",
        "rocket", "skyscraper", "capital", "venture", "disruption", "enterprise"
    ]
    motion_profiles = ["forward_momentum", "ascending_tilt", "executive_sweep", "metric_surge"]
    color_palettes = {
        "cobalt": (37, 99, 235),
        "emerald_growth": (16, 185, 129),
        "navy_executive": (15, 23, 42),
        "pure_white": (255, 255, 255),
    }
    supported_3d_objects = ["growth_arrow_3d", "startup_rocket_3d", "skyscraper_tower_3d", "gold_bar_3d"]

    def resolve_scene_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        txt = f"{scene_dict.get('spoken_line', '')} {scene_dict.get('on_screen_text', '')} {scene_dict.get('visual_description', '')} {topic}".lower()

        detected_objects = []
        if any(k in txt for k in ["rocket", "launch", "startup", "founder", "velocity", "moonshot", "scaleup", "disruption"]):
            detected_objects.append(("startup_rocket_3d", "3D Sleek Aerospace Startup Rocket", ["Ion Propulsion Thrust", "Orbital Ascent Trajectory", "Executive Blue Jet Glow"]))
        if any(k in txt for k in ["skyscraper", "tower", "enterprise", "corporate", "company", "headquarters", "empire"]):
            detected_objects.append(("skyscraper_tower_3d", "3D Modern Geometric Skyscraper Spire", ["Reflective Glass Curtain Walls", "Ascending Perspective Lines", "Metropolitan Skyline Glow"]))
        if any(k in txt for k in ["capital", "valuation", "fundraising", "investor", "equity", "treasury", "profit", "cashflow"]):
            detected_objects.append(("gold_bar_3d", "3D Solid Gold Treasury Bullion Bar", ["Investment Hallmark Stamp", "Warm Specular Glint", "Executive Boardroom Horizon"]))
        if any(k in txt for k in ["growth", "sales", "revenue", "customers", "marketing", "funnel", "scale", "strategy", "metrics"]):
            detected_objects.append(("growth_arrow_3d", "3D Upward Kinetic Growth Trajectory Arrow", ["Ascending Metric Path", "Glowing Horizon Trail", "Corporate Horizon Blue"]))

        camera_motions = ["dolly_in", "tracking_pan", "orbit_clockwise", "floating_drift", "dolly_out"]
        cam_motion = camera_motions[scene_idx % len(camera_motions)]

        if detected_objects:
            selected_idx = scene_idx % len(detected_objects)
            primary_obj_type, primary_subj, base_secondaries = detected_objects[selected_idx]
            secondaries = list(base_secondaries)
            for idx, (other_type, other_subj, _) in enumerate(detected_objects):
                if idx != selected_idx and other_subj not in secondaries:
                    secondaries.append(other_subj)
            scene_desc = f"Kinetic 3D {primary_subj} soaring upward with sharp executive {cam_motion} perspective, framed by {', '.join(secondaries[:2])} - Phase {scene_idx + 1}"
        else:
            cycle_idx = scene_idx % len(self.supported_3d_objects)
            fallback_specs = [
                ("growth_arrow_3d", "3D Upward Kinetic Growth Trajectory Arrow", ["Exponential Metrics Line", "Cobalt Horizon Trail"]),
                ("startup_rocket_3d", "3D Sleek Aerospace Startup Rocket", ["Velocity Ion Trail", "Dynamic Ascent Angle"]),
                ("skyscraper_tower_3d", "3D Modern Geometric Skyscraper Spire", ["Geometric Glass Facade", "Corporate Skyline Rays"]),
                ("gold_bar_3d", "3D Solid Gold Treasury Bullion Bar", ["Hallmark Precision Stamp", "Specular Metal Glint"]),
            ]
            primary_obj_type, primary_subj, secondaries = fallback_specs[cycle_idx]
            scene_desc = f"Executive 3D {primary_subj} progressing dynamically via {cam_motion} with {', '.join(secondaries)} in high-altitude boardroom space - Phase {scene_idx + 1}"

        badges = ["GROWTH SHIFT", "STARTUP VELOCITY", "ENTERPRISE CODE", "MARKET LEADERSHIP", "EXECUTIVE FOCUS"]
        badge = badges[scene_idx % len(badges)]

        return VisualSceneSpec(
            visual_type="procedural_3d",
            primary_subject=primary_subj,
            secondary_subjects=secondaries,
            niche=self.niche_id,
            scene_description=scene_desc,
            environment="modern_executive_boardroom",
            camera_motion=cam_motion,
            object_motion="floating_pulse" if scene_idx % 2 == 0 else "axial_rotation",
            lighting="cinematic_chiaroscuro",
            particle_effects="golden_bokeh_rays",
            color_palette="cobalt_emerald",
            accent_color=self.color_palettes["cobalt"] if scene_idx % 2 == 0 else self.color_palettes["emerald_growth"],
            bg_style="cyber",
            object_3d_type=primary_obj_type,
            asset_requirements={"radius": 240},
            topic_badge=badge,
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
        "pc master race", "fps", "streamer", "console", "gameplay", "boss fight",
        "controller", "token", "crystal", "mana", "powerup", "quest"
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
        txt = f"{scene_dict.get('spoken_line', '')} {scene_dict.get('on_screen_text', '')} {scene_dict.get('visual_description', '')} {topic}".lower()

        detected_objects = []
        if any(k in txt for k in ["controller", "console", "gameplay", "esports", "playstation", "xbox", "pc gaming", "pro gamer"]):
            detected_objects.append(("game_controller_3d", "3D Matte Black Esports Controller", ["Illuminated Thumbsticks", "Ergonomic Textured Grips", "Neon Accent Rings"]))
        if any(k in txt for k in ["arcade", "retro", "token", "coin", "insert coin", "high score", "pixel", "classic"]):
            detected_objects.append(("arcade_token_3d", "3D Brass Retro Arcade Coin", ["Embossed Pixel Star Relief", "Metallic Coin Edge Ridges", "Neon CRT Scanline Glow"]))
        if any(k in txt for k in ["crystal", "rpg", "mana", "energy", "lore", "fantasy", "item", "loot", "quest", "gaming"]):
            detected_objects.append(("poly_crystal_3d", "3D Low-Poly Iridescent Energy Crystal", ["Prismatic Facet Reflections", "Floating Energy Shards", "Gamer Neon Magenta Aura"]))

        camera_motions = ["tracking_pan", "orbit_clockwise", "dolly_in", "floating_drift", "dolly_out"]
        cam_motion = camera_motions[scene_idx % len(camera_motions)]

        if detected_objects:
            selected_idx = scene_idx % len(detected_objects)
            primary_obj_type, primary_subj, base_secondaries = detected_objects[selected_idx]
            secondaries = list(base_secondaries)
            for idx, (other_type, other_subj, _) in enumerate(detected_objects):
                if idx != selected_idx and other_subj not in secondaries:
                    secondaries.append(other_subj)
            scene_desc = f"Vibrant 3D {primary_subj} levitating with RGB chromatic glow via {cam_motion}, accompanied by {', '.join(secondaries[:2])} in dark esports arena - Phase {scene_idx + 1}"
        else:
            cycle_idx = scene_idx % len(self.supported_3d_objects)
            fallback_specs = [
                ("poly_crystal_3d", "3D Low-Poly Iridescent Energy Crystal", ["RGB Chromatic Edges", "Neon Polygon Lattice"]),
                ("game_controller_3d", "3D Matte Black Esports Controller", ["Illuminated Analog Sticks", "Glowing D-Pad Matrix"]),
                ("arcade_token_3d", "3D Brass Retro Arcade Coin", ["Embossed Arcade Logo", "Golden CRT Reflections"]),
            ]
            primary_obj_type, primary_subj, secondaries = fallback_specs[cycle_idx]
            scene_desc = f"Esports-ready 3D {primary_subj} rotating via {cam_motion} with {', '.join(secondaries)} under neon reactive arena lighting - Phase {scene_idx + 1}"

        badges = ["PRO GAMING", "ESPORTS READY", "HIGH SCORE", "LEVEL UP", "NEXT GEN"]
        badge = badges[scene_idx % len(badges)]

        return VisualSceneSpec(
            visual_type="procedural_3d",
            primary_subject=primary_subj,
            secondary_subjects=secondaries,
            niche=self.niche_id,
            scene_description=scene_desc,
            environment="neon_esports_arena",
            camera_motion=cam_motion,
            object_motion="axial_rotation" if scene_idx % 2 == 0 else "floating_pulse",
            lighting="neon_cyber",
            particle_effects="cyber_matrix_dust",
            color_palette="magenta_cyan",
            accent_color=self.color_palettes["magenta"] if scene_idx % 2 == 0 else self.color_palettes["electric_cyan"],
            bg_style="cyber",
            object_3d_type=primary_obj_type,
            asset_requirements={"radius": 240},
            topic_badge=badge,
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
    visual_vocabulary = ["general", "insights", "knowledge", "facts", "tips", "concept", "principle", "breakthrough"]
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
        camera_motions = ["dolly_in", "orbit_clockwise", "tracking_pan", "floating_drift", "dolly_out"]
        cam_motion = camera_motions[scene_idx % len(camera_motions)]

        lighting_styles = ["cinematic_chiaroscuro", "warm_golden", "clean_studio", "cinematic_chiaroscuro", "warm_golden"]
        lighting_style = lighting_styles[scene_idx % len(lighting_styles)]

        badges = ["CORE INSIGHT", "CRITICAL PRINCIPLE", "KEY SHIFT", "DEEP LOGIC", "ACTIONABLE RULE"]
        badge = badges[scene_idx % len(badges)]

        return VisualSceneSpec(
            visual_type="procedural_3d",
            primary_subject=f"3D Kinetic Geometric Structure (Phase {scene_idx + 1})",
            secondary_subjects=["Rotating Platinum Facets", "Ambient Floating Motes", "Kinetic Ripple Waves"],
            niche=self.niche_id,
            scene_description=f"Elegant 3D geometric titanium-platinum core rotating smoothly with dynamic kinetic ripples and subtle depth motes in modern void (Phase {scene_idx + 1})",
            environment="modern_studio_void",
            camera_motion=cam_motion,
            object_motion="axial_rotation" if scene_idx % 2 == 0 else "floating_pulse",
            lighting=lighting_style,
            particle_effects="golden_bokeh_rays" if scene_idx % 2 == 0 else "stardust_nebula",
            color_palette="gold_slate",
            accent_color=self.color_palettes["gold"],
            bg_style="space",
            object_3d_type="abstract_geometry_3d",
            asset_requirements={"radius": 240},
            topic_badge=badge,
        )

    def get_fallback_visual(
        self,
        scene_dict: Dict[str, Any],
        topic: str,
        scene_idx: int,
        total_scenes: int,
    ) -> VisualSceneSpec:
        return self.resolve_scene_visual(scene_dict, topic, scene_idx, total_scenes)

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
            "astrological": "astrology_spirituality",
            "vedic": "astrology_spirituality",
            "spirituality": "astrology_spirituality",
            "spiritual": "astrology_spirituality",
            "rudraksha": "astrology_spirituality",
            "rudraksh": "astrology_spirituality",
            "crystal": "astrology_spirituality",
            "crystals": "astrology_spirituality",
            "gemstone": "astrology_spirituality",
            "gemstones": "astrology_spirituality",
            "kundli": "astrology_spirituality",
            "kundali": "astrology_spirituality",
            "shani": "astrology_spirituality",
            "saturn": "astrology_spirituality",
            "shiva": "astrology_spirituality",
        }
        for kw, target_id in alias_map.items():
            if kw in clean:
                return cls._adapters[target_id]

        # Unknown / Generic niche: default to neutral abstract adapter, NEVER astrology!
        return cls._adapters["custom_neutral"]
