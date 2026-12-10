"""Build ONE clean VPS1 Omni 1.2 Flash queue (21 clips total, run with --concurrency 2):
  1. First 5 clips (`qw_hw_01..05`): Pure dark-industrial photorealistic IMAX GPU / Blackwell / data-center
     hardware motion clips for the Qwen4-35B-A3B-OBLITERATED Colab Hoster 60fps Hard Edit (ZERO anime!).
  2. Next 16 clips (`nb3_nat_01..06`, `sg_nat_01..05`, `fa_nat_01..05`): ALL 3 PlayStation 2 / Mafia City /
     Billionaire Dramas generated WITHOUT flat Gemini TTS preset voice locks (`voices` omitted!) so
     Omni 1.2 Flash generates 100% RAW, EXPRESSIVE, EMOTIONAL NATIVE VIDEO-MODEL ACTING + NATURAL FOLEY!
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

OUT_JSON = Path(r"C:\Projekte\marketing-video-forge\campaigns\combined_rebuild_jobs.json")
PORTRAITS = Path(r"C:\Projekte\marketing-video-forge\campaigns\ps2-billionaire-dramas\portraits")

HW_STYLE = (
    "RAW UNCAPTIONED LIVE-ACTION CINEMA FOOTAGE — ABSOLUTELY NO TEXT, NO LETTERS, NO NUMBERS, NO LOGOS, "
    "NO HUD, NO WATERMARK ANYWHERE ON SCREEN. Ultra-sharp 35mm IMAX dark industrial hardware cinematography, "
    "extreme chiaroscuro lighting, stark obsidian blacks, brushed gunmetal titanium, piercing cold white & subtle "
    "molten amber rim highlights, high-speed dynamic camera movement, tactile metallic reflections, zero anime, "
    "zero cartoon, zero purple/neon glow, full-bleed 16:9."
)

HW_JOBS: list[dict[str, Any]] = [
    {
        "name": "qw_hw_01_racks",
        "group": "qwen_hw",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous high-speed tracking shot, no scene cuts. {HW_STYLE} "
            "Camera races fast down a monumental dark concrete hyperscale AI data center corridor lined with towering "
            "matte-black liquid-cooled GPU server racks. Sharp white status LEDs strobe rhythmically in perspective, "
            "heat haze shimmers through piercing overhead white volumetric light shafts, cooling fans spin intensely. "
            "Audio: deep mechanical turbine hum and server airflow only, no speech, no music."
        ),
    },
    {
        "name": "qw_hw_02_silicon",
        "group": "qwen_hw",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous extreme macro flyover shot, no scene cuts. {HW_STYLE} "
            "Camera swoops aggressively inches above a colossal gleaming obsidian-black and brushed-gold AI GPU silicon die "
            "and towering HBM3e memory stacks. Blinding white and warm amber micro-electrical pulses surge visibly across "
            "dense metallic circuit pathways like lightning across a dark city grid. Shallow depth of field, razor-sharp focus. "
            "Audio: subtle sub-frequency electrical hum only, no speech, no music."
        ),
    },
    {
        "name": "qw_hw_03_blades",
        "group": "qwen_hw",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous dynamic low-angle orbital shot, no scene cuts. {HW_STYLE} "
            "A massive heavy industrial black-steel GPU compute monolith with exposed precision copper heat pipes and "
            "machined aluminum heatsink fins locks violently into a dark hydraulic server chassis with a sharp burst of "
            "white cryogenic cooling mist venting across stark backlit shadows. "
            "Audio: crisp metallic mechanical lock and pneumatic hiss only, no speech, no music."
        ),
    },
    {
        "name": "qw_hw_04_fibers",
        "group": "qwen_hw",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous kinetic forward dolly shot, no scene cuts. {HW_STYLE} "
            "Camera pushes rapidly through a cavernous dark steel server bridge where hundreds of thick braided matte-black "
            "high-bandwidth fiber-optic cables converge into a central illuminated switching core, pulsing bursts of blinding "
            "pure white light racing down transparent optical conduits toward the lens. "
            "Audio: low resonant electrical surge only, no speech, no music."
        ),
    },
    {
        "name": "qw_hw_05_console",
        "group": "qwen_hw",
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "prompt": (
            f"Continuous dramatic close-up shot, no scene cuts. {HW_STYLE} "
            "Tight dark cinematic shot of an engineer's hands decisively slamming the Enter key on a heavy brushed-aluminum "
            "mechanical keyboard in a pitch-dark concrete command bunker, instantly triggering blinding white light sweeping "
            "across metallic server racks behind the desk as cooling turbines roar alive. "
            "Audio: sharp crisp mechanical keystroke thock and rising server turbine roar only, no speech, no music."
        ),
    },
]

# ---------------------------------------------------------------------------
# PS2 BILLIONAIRE DRAMAS — ZERO FLAT TTS VOICE CLONES (`voices` OMITTED!)
# Let Omni 1.2 Flash act NATIVELY with maximum raw emotion, yelling, gasps,
# angry desk slams, scoffing laughs, and dramatic voice acting!
# ---------------------------------------------------------------------------
PS2_STYLE = (
    "RAW UNCAPTIONED VIDEO GAME CUTSCENE — ABSOLUTELY NO SUBTITLES, NO CAPTIONS, NO TEXT OVERLAYS, "
    "NO HUD, NO WATERMARK ANYWHERE ON SCREEN. Early-2000s PlayStation 2 era stylized 3D CGI video game "
    "cutscene, crisp angular low-poly character models with smooth slightly glossy Gouraud shading, "
    "chiseled stylized GTA and Mafia City 2005 game facial geometry, highly expressive dramatic animated "
    "eyebrows and wide mouth lip-sync, warm golden sunset skyscraper penthouse lighting, zero photorealism, "
    "clean full-bleed 16:9 frame with zero black borders."
)

PENTHOUSE = (
    "Inside a lavish early-2000s PS2 billionaire skyscraper penthouse office at golden hour sunset, "
    "floor-to-ceiling glass windows overlooking stylized low-poly amber city skyscrapers, dark mahogany "
    "and black marble executive desk, tufted brown leather chair, rich wood wall paneling."
)

# Notice: NO `voices` field! Voice character & raw emotion directed directly into Omni's native audio engine!
NATIVE_VOICE_BIBLE: dict[str, tuple[str, str]] = {
    "Vito": (
        "vito_ps2.jpg",
        "a deep, gravelly, raspy 52-year-old Italian-American mafia billionaire boss voice dripping with raw emotional intensity, menacing pauses, and ruthless power",
    ),
    "Rico": (
        "rico_ps2.jpg",
        "a frantic, high-energy, cracking 28-year-old panicked young crook voice shouting with genuine desperate terror, breathless gasps, and comedic emotional meltdown",
    ),
    "Sloane": (
        "sloane_ps2.jpg",
        "a razor-sharp, cold, sarcastic 31-year-old billionaire woman voice with a sly scoffing smirk, biting contempt, and effortlessly dominant charisma",
    ),
}


def ps2_native_job(
    name: str,
    campaign: str,
    speaker: str,
    framing: str,
    emotion: str,
    line: str,
    exit_action: str,
) -> dict[str, Any]:
    portrait_file, voice_desc = NATIVE_VOICE_BIBLE[speaker]
    return {
        "name": name,
        "group": f"ps2_{campaign}",
        "campaign": campaign,
        "aspect_ratio": "16:9",
        "duration": 8,
        "model": "omni-1.2-flash",
        "speaker": speaker,
        "line": line,
        "reference_images": [str(PORTRAITS / portrait_file)],
        # INTENTIONALLY NO `voices` KEY -> 100% raw expressive native video-model acting + natural foley!
        "prompt": (
            f"Continuous unbroken medium shot, zero scene cuts, zero black borders, full-bleed frame. "
            f"{PS2_STYLE} {PENTHOUSE} {framing} "
            f"The character speaks immediately at frame zero in {voice_desc}, performing with {emotion}, "
            f"delivering this exact line with raw human emotion, natural volume shifts, and dramatic timing without repeating words: "
            f"\"{line}\" Right as the final word lands, {exit_action}. "
            f"Audio: raw expressive lip-synced voice acting and natural physical foley (desk slams, paper crinkles, breaths) ONLY. "
            f"Strictly NO background music, NO soundtrack."
        ),
    }


PS2_JOBS: list[dict[str, Any]] = [
    # --- DRAMA 1: NB 3 STUDIO ---
    ps2_native_job(
        "nb3_nat_01", "nb3", "Rico",
        "Dynamic medium close-up on the panicked young man in the burgundy velvet blazer slamming BOTH palms hard onto the black marble penthouse desk at frame zero, eyes bulging in terror and sweating.",
        "explosive frantic panic, loud shouting and breathless desperation",
        "Boss! Twenty Photoshop editors just quit! We owe ten 3D Normandy scenes by midnight!",
        "he throws both hands onto his head and groans in total meltdown",
    ),
    ps2_native_job(
        "nb3_nat_02", "nb3", "Sloane",
        "Sharp medium close-up on the auburn-haired woman in the ivory blazer and dark cat-eye sunglasses perched slightly down, letting out a sharp amused scoff and raising one eyebrow with icy contempt.",
        "amused, cutting, ice-cold sarcastic laugh followed by effortless smug superiority",
        "Ha! Twenty editors? Cute. I fired my entire art department yesterday.",
        "she slowly pushes her dark cat-eye sunglasses back up her nose with a ruthless smirk",
    ),
    ps2_native_job(
        "nb3_nat_03", "nb3", "Vito",
        "Symmetrical power close-up on the silver-templed mafia boss in the charcoal pinstripe suit seated in his massive leather wingback chair, fingers steepled under his chin, leaning slightly forward.",
        "low, rumbling, dangerously calm mafia boss gravitas with subtle menacing amusement",
        "Show him, Sloane. How does a billionaire animate one still image?",
        "he gives one slow, intimidating half-nod without blinking",
    ),
    ps2_native_job(
        "nb3_nat_04", "nb3", "Sloane",
        "Tight charismatic close-up on the woman in the ivory blazer leaning forward with a sharp commanding point toward an off-screen monitor.",
        "punchy, electric, triumphant executive confidence building to a crisp snap",
        "NB 3 Studio! Native 4K, fourteen ratios, and one click explodes it into four 3D PNG layers!",
        "she snaps her fingers crisply with a loud audible snap and a victorious cold smile",
    ),
    ps2_native_job(
        "nb3_nat_05", "nb3", "Rico",
        "Tight dramatic close-up on the young crook in the burgundy blazer gripping the marble desk, jaw dropping wide in wild bug-eyed PS2 shock and genuine awe.",
        "gasping, loud, shrill disbelief and mind-blown excitement",
        "Wait, those planes are floating in 3D?! How many thousands did that cost?!",
        "he stares off-screen blinking wildly with his mouth hanging open",
    ),
    ps2_native_job(
        "nb3_nat_06", "nb3", "Vito",
        "Symmetrical intimidating close-up on the pinstripe mafia boss leaning forward with an icy, stone-cold scowl straight ahead.",
        "deep, gravelly, merciless chilling contempt dropping hard on 'You're fired'",
        "Three tenths of a cent on TubeAPI. You're fired, Rico. Get out of my penthouse.",
        "he flicks one hand dismissively toward the door with a ruthless sneer",
    ),
    # --- DRAMA 2: TUBEAPI SONG GENERATION ---
    ps2_native_job(
        "sg_nat_01", "song_gen", "Rico",
        "Urgent medium close-up on the panicked man in the burgundy blazer waving a stiff printed legal notice frantically over the marble desk, sweating in pure dread.",
        "high-pitched frantic terror, voice cracking with panic",
        "Boss! Record label lawyers just froze our half-million-dollar YouTube payout over a stock beat!",
        "he slams the legal letter flat onto the marble desk with a loud slap",
    ),
    ps2_native_job(
        "sg_nat_02", "song_gen", "Vito",
        "Dead-center ominous close-up on the silver-templed boss sitting dead still in his leather chair, heavy brows lowering into volcanic quiet fury.",
        "whisper-quiet volcanic rage, slow gravelly menacing growl boiling underneath",
        "You paid a stock library, and let lawyers touch my money?",
        "he slams one index finger heavily onto the marble desk staring daggers",
    ),
    ps2_native_job(
        "sg_nat_03", "song_gen", "Sloane",
        "Sleek medium close-up on the woman in the ivory blazer standing by the sunset penthouse windows holding up a dark smartphone with a sharp smug grin.",
        "sly, dismissive, effortlessly cool confidence ending with a teasing commanding drop",
        "Amateur hour. TubeAPI generates full radio songs, custom lyrics, and four isolated stems in one call. Listen.",
        "she taps the phone screen crisply once and tilts her chin up smugly",
    ),
    ps2_native_job(
        "sg_nat_04", "song_gen", "Rico",
        "Tight medium close-up on the burgundy-blazer crook whipping his head up in wild bug-eyed PS2 astonishment and grabbing both sides of his head.",
        "breathless, loud, jaw-dropped comedic shock and disbelief",
        "Hold on, that's AI?! Real vocals, real chorus, and zero copyright strikes?!",
        "he clutches his temples staring off-screen completely floored",
    ),
    ps2_native_job(
        "sg_nat_05", "song_gen", "Vito",
        "Symmetrical power close-up on the mafia boss leaning back comfortably into his leather throne with a ruthless, triumphant billionaire smirk.",
        "deep, smooth, swaggering mob-boss victory and icy dark humor",
        "Zero Content ID claims. Same TubeAPI key as our video and voice. Send the lawyers my regards.",
        "he adjusts his slate tie smoothly and holds a cold satisfied smirk",
    ),
    # --- DRAMA 3: TUBEAPI FOOTAGE ANALYSIS ---
    ps2_native_job(
        "fa_nat_01", "footage_analysis", "Vito",
        "Intense medium close-up on the silver-templed mafia boss slamming his closed fist violently onto the black marble desk at frame zero with explosive fury.",
        "booming, furious, intimidating mob-boss shouting anger",
        "Rico! The billionaire client canceled our contract! Your AI Short had six fingers and broken captions!",
        "he jabs one accusing finger sharply forward with a furious scowl",
    ),
    ps2_native_job(
        "fa_nat_02", "footage_analysis", "Rico",
        "Frantic medium close-up on the sweating crook in the burgundy blazer throwing both arms wide in desperate pleading panic.",
        "fast, breathless, defensive yelling and frantic desperation",
        "Boss, we shipped fifty videos at midnight! No human alive can watch every single frame!",
        "he wipes sweat off his forehead with wide terrified eyes",
    ),
    ps2_native_job(
        "fa_nat_03", "footage_analysis", "Sloane",
        "Sharp medium close-up on the ivory-blazer woman crossing her arms coolly in front of the golden skyline, peering over her cat-eye sunglasses with biting disdain.",
        "brisk, cutting, ice-cold contempt and razor-sharp billionaire authority",
        "Then stop using humans. TubeAPI Footage Analysis screens fifty videos in one batch and auto-rejects slop!",
        "she pushes her cat-eye sunglasses back up with a cold triumphant smirk",
    ),
    ps2_native_job(
        "fa_nat_04", "footage_analysis", "Rico",
        "Tight medium close-up on the burgundy-blazer crook leaning hard across the marble desk with wide bug-eyed realization.",
        "rapid-fire stunned amazement and frantic curiosity",
        "Wait, it catches six-finger glitches, bad captions, and weak hooks automatically?! What does that cost?!",
        "he slaps both palms onto the marble desk staring in pure disbelief",
    ),
    ps2_native_job(
        "fa_nat_05", "footage_analysis", "Vito",
        "Symmetrical executive close-up on the pinstripe boss sitting tall with hands clasped calmly on the marble desk, uttering cold ruthless dismissal.",
        "deep, gravelly, ice-cold deadpan finality dropping hard on 'Pack your desk, Rico'",
        "Six cents a minute, and one free review on sign-up at TubeAPI. Pack your desk, Rico.",
        "he turns his head slowly away in cold merciless billionaire dismissal",
    ),
]


def main() -> None:
    all_jobs = HW_JOBS + PS2_JOBS
    OUT_JSON.write_text(json.dumps(all_jobs, indent=2), encoding="utf-8")
    print(f"WROTE {len(all_jobs)} jobs -> {OUT_JSON} (5 Qwen HW + 16 Native-Acting PS2)")


if __name__ == "__main__":
    main()
