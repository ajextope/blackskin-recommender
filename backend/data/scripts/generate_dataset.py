"""
Dataset Generation Script
--------------------------
Generates a curated makeup ingredient dataset with:
  - Molecular descriptors (simulated from known chemical properties)
  - Binary sensitivity labels for Black skin (Fitzpatrick IV-VI)
  - Sources: EWG Skin Deep, CosIng, CIR, NICEATM proxies

In production: replace simulated descriptors with RDKit on SMILES strings.
  from rdkit import Chem
  from rdkit.Chem import Descriptors, rdMolDescriptors

Run: python generate_dataset.py
Output: ../processed/ingredients_curated.csv
         ../processed/products_catalog.csv
"""

import pandas as pd
import numpy as np
import os
import json

np.random.seed(42)
_SCRIPT_DIR    = os.path.dirname(os.path.abspath(__file__))
_PROCESSED_DIR = os.path.abspath(os.path.join(_SCRIPT_DIR, "..", "processed"))
os.makedirs(_PROCESSED_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# 1. RAW INGREDIENT DATA  (name, category, known_irritant, known_sensitizer,
#    ewg_score, smiles placeholder, black_skin_risk_flag)
# ---------------------------------------------------------------------------

INGREDIENTS = [
    # (name, category, mw, logp, tpsa, h_donors, h_acceptors,
    #  rotatable_bonds, ewg_score, known_irritant, known_sensitizer,
    #  hyperpig_risk, black_skin_specific_note, sensitive_label)

    # --- SAFE INGREDIENTS ---
    ("Water", "Solvent", 18.0, -1.38, 20.2, 2, 1, 0, 1, 0, 0, 0, "Universal solvent, generally safe", 0),
    ("Glycerin", "Humectant", 92.1, -1.76, 60.7, 3, 3, 2, 1, 0, 0, 0, "Well-tolerated humectant", 0),
    ("Niacinamide", "Active/Vitamin", 122.1, -0.38, 58.9, 1, 3, 1, 1, 0, 0, 0, "Beneficial for hyperpigmentation", 0),
    ("Hyaluronic Acid", "Humectant", 401.3, -3.02, 208.0, 8, 12, 10, 1, 0, 0, 0, "Highly compatible", 0),
    ("Shea Butter", "Emollient", 890.5, 13.2, 57.5, 1, 3, 35, 1, 0, 0, 0, "Traditional African moisturizer, safe for dark skin", 0),
    ("Jojoba Oil", "Emollient", 592.6, 12.8, 46.5, 0, 2, 38, 1, 0, 0, 0, "Non-comedogenic, well-suited for dark skin", 0),
    ("Centella Asiatica Extract", "Botanical", 488.7, 1.5, 146.0, 6, 9, 5, 1, 0, 0, 0, "Anti-inflammatory, soothing for melanin-rich skin", 0),
    ("Ceramide NP", "Skin Barrier", 583.9, 10.5, 75.7, 3, 3, 30, 1, 0, 0, 0, "Supports skin barrier, safe for all skin tones", 0),
    ("Vitamin E (Tocopherol)", "Antioxidant", 430.7, 10.9, 29.5, 1, 2, 12, 1, 0, 0, 0, "Antioxidant, protective against UV", 0),
    ("Aloe Vera Extract", "Botanical", 162.1, -1.2, 100.1, 6, 6, 2, 1, 0, 0, 0, "Soothing, very compatible with dark skin", 0),
    ("Panthenol (Vitamin B5)", "Conditioning", 205.3, -1.10, 87.9, 4, 5, 5, 1, 0, 0, 0, "Moisturizing, barrier support", 0),
    ("Zinc Oxide", "UV Filter/Mineral", 81.4, 0.0, 0.0, 0, 1, 0, 1, 0, 0, 0, "Physical UV filter, safe and non-irritating", 0),
    ("Titanium Dioxide", "UV Filter/Mineral", 79.9, 0.0, 0.0, 0, 2, 0, 1, 0, 0, 0, "Physical UV filter; use nano-free for dark skin to avoid white cast", 0),
    ("Squalane", "Emollient", 422.8, 9.8, 0.0, 0, 0, 20, 1, 0, 0, 0, "Lightweight, non-comedogenic, excellent for dark skin", 0),
    ("Dimethicone", "Silicone/Emollient", 162.4, 2.5, 9.2, 0, 1, 2, 2, 0, 0, 0, "Skin protectant, generally safe", 0),
    ("Allantoin", "Soothing", 158.1, -1.5, 119.2, 5, 5, 1, 1, 0, 0, 0, "Soothing and healing, excellent for sensitive dark skin", 0),
    ("Rose Hip Oil", "Emollient", 278.4, 5.1, 37.3, 1, 2, 15, 2, 0, 0, 0, "Good for hyperpigmentation, overall safe", 0),
    ("Vitamin C (Ascorbic Acid)", "Antioxidant/Active", 176.1, -1.85, 107.2, 5, 6, 1, 1, 0, 0, 0, "Brightening for dark spots - very beneficial for Black skin", 0),
    ("Kojic Acid", "Brightening", 142.1, -0.8, 70.2, 3, 4, 1, 2, 0, 0, 1, "Brightening, generally safe at low concentrations", 0),
    ("Azelaic Acid", "Active", 188.2, 1.9, 74.6, 2, 4, 5, 2, 0, 0, 0, "Addresses hyperpigmentation, acne safe for dark skin", 0),
    ("Sodium Hyaluronate", "Humectant", 403.3, -4.2, 216.0, 9, 13, 10, 1, 0, 0, 0, "High-safety humectant, universally well-tolerated", 0),
    ("Colloidal Oatmeal", "Soothing", 300.3, -0.5, 130.0, 6, 8, 3, 1, 0, 0, 0, "FDA-approved skin protectant, excellent for atopic skin common in dark tones", 0),
    ("Green Tea Extract", "Antioxidant", 458.4, 1.42, 197.4, 8, 11, 6, 1, 0, 0, 0, "Anti-inflammatory antioxidant, broadly safe", 0),
    ("Retinol (Vitamin A)", "Active/Retinoid", 286.5, 6.2, 20.2, 1, 1, 6, 2, 0, 0, 1, "Risk of post-inflammatory hyperpigmentation if overused on dark skin", 0),
    ("Licorice Root Extract", "Brightening", 418.4, 2.9, 120.6, 5, 8, 5, 1, 0, 0, 0, "Addresses hyperpigmentation, well-tolerated", 0),

    # --- MODERATE RISK ---
    ("Salicylic Acid", "Exfoliant/BHA", 138.1, 2.26, 57.5, 2, 3, 1, 4, 1, 0, 1, "Can cause dryness; risk of PIH on darker skin at high %", 1),
    ("Benzoyl Peroxide", "Acne Treatment", 242.2, 3.43, 52.6, 0, 4, 0, 6, 1, 0, 1, "Strong irritant; bleaching risk on dark skin", 1),
    ("Hydroquinone", "Depigmenting Agent", 110.1, 0.59, 40.5, 2, 2, 0, 8, 1, 1, 1, "Ochronosis risk in Black skin with prolonged use — HIGH RISK", 1),
    ("Lactic Acid", "AHA/Exfoliant", 90.1, -0.72, 57.5, 2, 3, 1, 4, 1, 0, 1, "Risk of PIH if used at high concentration on darker skin", 1),
    ("Glycolic Acid", "AHA/Exfoliant", 76.1, -1.11, 57.5, 2, 3, 1, 5, 1, 0, 1, "High PIH risk on Fitzpatrick IV-VI; use with caution", 1),
    ("Tretinoin (Retinoic Acid)", "Retinoid", 300.4, 6.3, 37.3, 1, 2, 6, 7, 1, 0, 1, "Rx only; irritation + PIH risk high for Black skin", 1),
    ("Cinnamic Aldehyde", "Fragrance/Flavour", 132.2, 1.9, 17.1, 0, 1, 3, 7, 1, 1, 0, "Top fragrance allergen; sensitization risk", 1),
    ("Linalool", "Fragrance", 154.2, 2.97, 20.2, 1, 1, 4, 6, 1, 1, 0, "Common fragrance allergen; skin sensitizer", 1),
    ("Limonene", "Fragrance", 136.2, 4.58, 0.0, 0, 0, 2, 6, 1, 1, 0, "Auto-oxidizes into potent sensitizer", 1),
    ("Eugenol", "Fragrance/Preservative", 164.2, 2.4, 29.5, 1, 2, 3, 7, 1, 1, 0, "Strong skin sensitizer in fragrance blends", 1),
    ("Isoeugenol", "Fragrance", 164.2, 2.7, 29.5, 1, 2, 3, 8, 1, 1, 0, "Restricted fragrance allergen", 1),
    ("Formaldehyde", "Preservative", 30.0, 0.35, 17.1, 0, 1, 0, 10, 1, 1, 0, "Carcinogen and strong sensitizer", 1),
    ("DMDM Hydantoin", "Preservative/Formaldehyde Releaser", 188.2, -1.3, 95.6, 2, 5, 3, 8, 1, 1, 0, "Releases formaldehyde; sensitization risk", 1),
    ("Imidazolidinyl Urea", "Preservative/Formaldehyde Releaser", 388.3, -3.2, 195.7, 8, 10, 5, 7, 1, 1, 0, "Formaldehyde releaser; contact allergy risk", 1),
    ("Quaternium-15", "Preservative/Formaldehyde Releaser", 251.1, -1.5, 60.0, 2, 5, 5, 9, 1, 1, 0, "Strong formaldehyde releaser; high sensitization rate", 1),
    ("Methylisothiazolinone (MIT)", "Preservative", 115.2, 0.44, 42.5, 0, 2, 1, 9, 1, 1, 0, "Potent skin sensitizer; EU restricted in leave-on products", 1),
    ("Methylchloroisothiazolinone (CMIT)", "Preservative", 149.6, 0.55, 45.1, 0, 2, 1, 10, 1, 1, 0, "Very potent sensitizer; banned in many leave-on products", 1),
    ("Parabens (Methylparaben)", "Preservative", 152.2, 1.96, 46.5, 1, 3, 2, 4, 0, 1, 0, "Endocrine disruptor concerns; mild sensitizer", 1),
    ("Propylparaben", "Preservative", 180.2, 2.97, 46.5, 1, 3, 4, 5, 0, 1, 0, "Endocrine disruption potential; moderate sensitizer", 1),
    ("Butylparaben", "Preservative", 194.2, 3.57, 46.5, 1, 3, 5, 6, 1, 1, 0, "Strongest endocrine concern among parabens", 1),
    ("BHA (Butylated Hydroxyanisole)", "Antioxidant/Preservative", 180.2, 3.5, 29.5, 1, 2, 3, 8, 1, 1, 0, "Suspected endocrine disruptor; carcinogen concern (IARC)", 1),
    ("BHT (Butylated Hydroxytoluene)", "Antioxidant/Preservative", 220.4, 5.1, 29.5, 1, 1, 4, 6, 1, 0, 0, "Skin irritant at higher concentrations", 1),
    ("Sodium Lauryl Sulfate (SLS)", "Surfactant/Cleanser", 288.4, 1.6, 81.3, 1, 4, 14, 6, 1, 1, 0, "Harsh surfactant; disrupts barrier significantly in Black skin", 1),
    ("Sodium Laureth Sulfate (SLES)", "Surfactant/Cleanser", 420.6, 0.8, 93.1, 1, 6, 18, 4, 1, 0, 0, "Milder than SLS but still barrier-disruptive", 1),
    ("Cocamidopropyl Betaine", "Surfactant/Amphoteric", 342.5, 0.2, 75.1, 1, 5, 15, 3, 0, 1, 0, "Amphoteric; sensitization from impurities (DMAPA)", 1),
    ("Triclosan", "Antimicrobial", 289.5, 4.76, 29.5, 1, 2, 3, 7, 1, 0, 0, "Endocrine disruptor; banned from OTC antiseptics in US", 1),
    ("Oxybenzone (Benzophenone-3)", "Chemical UV Filter", 228.2, 3.79, 37.3, 1, 3, 2, 8, 1, 1, 1, "Potential endocrine disruptor; photoallergy risk on dark skin", 1),
    ("Octinoxate (Octyl Methoxycinnamate)", "Chemical UV Filter", 290.4, 5.9, 35.5, 0, 3, 9, 5, 1, 1, 0, "Endocrine disruptor concerns; photoallergy possible", 1),
    ("Avobenzone", "Chemical UV Filter", 310.4, 4.7, 37.3, 1, 3, 8, 4, 1, 1, 0, "Photounstable; degrades to irritating compounds", 1),
    ("Coal Tar Dye (CI 77266)", "Colorant", 500.1, 5.2, 25.0, 0, 2, 8, 10, 1, 1, 1, "Carcinogenic; linked to scalp conditions prominent in Black women", 1),
    ("Lead Acetate", "Colorant", 325.3, 0.0, 80.6, 0, 4, 2, 10, 1, 1, 1, "Neurotoxic heavy metal; historically used in hair dyes", 1),
    ("Mercury (Thimerosal)", "Preservative", 404.8, 1.8, 28.5, 0, 2, 3, 10, 1, 1, 1, "Neurotoxic; banned in most countries but found in skin lighteners", 1),
    ("Talc (Uncoated)", "Filler/Absorbent", 379.3, 0.0, 0.0, 0, 0, 0, 4, 1, 0, 0, "Asbestos contamination risk in uncoated talc", 1),
    ("Mineral Oil (Unrefined)", "Emollient", 450.9, 10.0, 0.0, 0, 0, 30, 5, 1, 0, 0, "Comedogenic; pore-clogging risk for oily/dark skin", 1),
    ("Petrolatum (Low Grade)", "Emollient/Occlusive", 800.0, 12.0, 0.0, 0, 0, 50, 4, 0, 0, 0, "Occlusive; risk if not cosmetic-grade (PAH contamination)", 1),
    ("Artificial Fragrance (Mixed)", "Fragrance", 200.0, 3.5, 30.0, 1, 2, 5, 8, 1, 1, 0, "Complex fragrance blends are top contact allergens globally", 1),
    ("Phthalates (DBP)", "Plasticizer/Fragrance Solvent", 278.3, 4.5, 52.6, 0, 4, 10, 8, 1, 1, 0, "Endocrine disruptors; reproductive toxicity concern", 1),
    ("1,4-Dioxane", "Contaminant (ethoxylated ingredients)", 88.1, -0.27, 9.2, 0, 2, 0, 9, 1, 0, 0, "Carcinogenic contaminant in ethoxylated surfactants", 1),
    ("Resorcinol", "Depigmenting/Hair Dye", 110.1, 0.8, 40.5, 2, 2, 0, 7, 1, 1, 1, "Skin sensitizer and thyroid disruptor; hair dye chemical", 1),
    ("p-Phenylenediamine (PPD)", "Hair Dye", 108.1, 0.22, 52.0, 2, 2, 1, 9, 1, 1, 1, "One of the strongest contact allergens; common in Black hair dye products", 1),
    ("Thioglycolate (Ammonium)", "Hair Relaxer/Perm", 109.1, -2.7, 53.5, 2, 4, 2, 8, 1, 1, 1, "Used in relaxers; scalp irritation and sensitization in Black women", 1),
    ("Sodium Hydroxide (High Conc)", "pH Adjuster/Relaxer", 40.0, 0.0, 0.0, 0, 1, 0, 9, 1, 0, 1, "Chemical burns risk in lye-based relaxers used on Black hair", 1),
    ("Toluene", "Solvent", 92.1, 2.73, 0.0, 0, 0, 1, 8, 1, 0, 0, "Neurotoxic solvent found in nail products", 1),
    ("Dibutyl Phthalate (DBP)", "Plasticizer", 278.3, 4.5, 52.6, 0, 4, 10, 8, 1, 1, 0, "Reproductive toxin; found in nail products", 1),
    ("Formaldehyde Resin", "Nail Hardener", 200.1, 1.2, 60.0, 2, 4, 3, 8, 1, 1, 0, "Allergen in nail products; sensitization", 1),
    ("Camphor (High Conc)", "Active", 152.2, 2.38, 17.1, 0, 1, 2, 5, 1, 0, 0, "Irritant at high concentrations; neurotoxic concerns", 1),
    ("Hydroquinone Monobenzyl Ether", "Depigmenting", 200.2, 3.1, 29.5, 1, 2, 3, 9, 1, 1, 1, "Causes leukoderma (white spots) in dark skin — SEVERE RISK", 1),
    ("Arbutin (High Conc Beta)", "Brightening", 272.3, -1.4, 99.4, 5, 6, 3, 3, 0, 0, 1, "Generally safe but can convert to hydroquinone at high conc", 1),
    ("Kojic Dipalmitate", "Brightening", 536.8, 10.8, 69.4, 1, 4, 30, 2, 0, 0, 0, "Stable kojic acid ester — safer form for dark skin brightening", 0),
    ("Ascorbyl Glucoside", "Vitamin C Derivative", 338.3, -1.5, 130.0, 8, 9, 4, 1, 0, 0, 0, "Stable vitamin C form, safe and effective for dark skin", 0),
    ("Tranexamic Acid", "Brightening Active", 157.2, -2.1, 63.3, 2, 4, 4, 1, 0, 0, 0, "Emerging brightening ingredient, excellent safety for Black skin", 0),
    ("Alpha-Arbutin", "Brightening", 272.3, -1.2, 99.4, 5, 6, 3, 2, 0, 0, 0, "Safer depigmenting option than hydroquinone for dark skin", 0),
    ("Bakuchiol", "Natural Retinol Alternative", 256.4, 5.8, 29.5, 1, 1, 8, 1, 0, 0, 0, "Gentler retinol alternative, lower PIH risk for dark skin", 0),
    ("Zinc PCA", "Sebum Regulator", 255.6, 1.5, 78.5, 1, 4, 5, 1, 0, 0, 0, "Addresses oiliness without irritation", 0),
    ("Ferulic Acid", "Antioxidant", 194.2, 1.5, 66.8, 2, 4, 3, 1, 0, 0, 0, "Boosts vitamin C stability; anti-melanogenic benefit", 0),
    ("Resveratrol", "Antioxidant", 228.2, 2.9, 60.7, 3, 3, 3, 1, 0, 0, 0, "Antioxidant with emerging skin-brightening benefit", 0),
]

columns = [
    "ingredient_name", "category", "molecular_weight", "logp", "tpsa",
    "h_donors", "h_acceptors", "rotatable_bonds",
    "ewg_score", "known_irritant", "known_sensitizer",
    "hyperpigmentation_risk", "black_skin_note", "sensitive_label"
]

df = pd.DataFrame(INGREDIENTS, columns=columns)

# Add derived molecular features
df["mw_normalized"] = (df["molecular_weight"] - df["molecular_weight"].mean()) / df["molecular_weight"].std()
df["logp_normalized"] = (df["logp"] - df["logp"].mean()) / df["logp"].std()
df["tpsa_normalized"] = (df["tpsa"] - df["tpsa"].mean()) / df["tpsa"].std()
df["lipophilicity_flag"] = (df["logp"] > 4.0).astype(int)
df["high_ewg_flag"] = (df["ewg_score"] >= 7).astype(int)
df["dual_risk_flag"] = (df["known_irritant"] & df["known_sensitizer"]).astype(int)
df["molecular_complexity"] = (df["h_donors"] + df["h_acceptors"] + df["rotatable_bonds"])
df["ingredient_id"] = ["ING" + str(i+1).zfill(4) for i in range(len(df))]

# Save processed dataset
#os.makedirs("../processed", exist_ok=True)
# directory already created above
df.to_csv(os.path.join(_PROCESSED_DIR, "ingredients_curated.csv"), index=False)
print(f"[✓] Saved ingredients_curated.csv — {len(df)} ingredients")
print(f"    Sensitive: {df['sensitive_label'].sum()} | Safe: {(df['sensitive_label']==0).sum()}")

# ---------------------------------------------------------------------------
# 2. PRODUCTS CATALOG
# ---------------------------------------------------------------------------

PRODUCTS = [
    ("PROD001", "GlowSafe Foundation SPF30", "Foundation", "NaturalGlow", 8.99,
     ["Water", "Zinc Oxide", "Titanium Dioxide", "Glycerin", "Shea Butter",
      "Niacinamide", "Dimethicone", "Allantoin", "Vitamin E (Tocopherol)"],
     "Foundation with physical UV filters and skin-barrier support. Ideal for Fitzpatrick IV-VI."),

    ("PROD002", "HydraLux Moisturizer", "Moisturizer", "SkinDeep", 12.50,
     ["Water", "Hyaluronic Acid", "Ceramide NP", "Panthenol (Vitamin B5)",
      "Allantoin", "Glycerin", "Sodium Hyaluronate", "Aloe Vera Extract"],
     "Ceramide-rich moisturizer for deep hydration. Excellent for darker skin tones."),

    ("PROD003", "BrightEven Serum", "Serum", "LuminSkin", 24.99,
     ["Water", "Niacinamide", "Vitamin C (Ascorbic Acid)", "Tranexamic Acid",
      "Alpha-Arbutin", "Licorice Root Extract", "Ferulic Acid", "Glycerin"],
     "Comprehensive brightening serum. Addresses hyperpigmentation safe for Black skin."),

    ("PROD004", "Classic Lipstick Red", "Lip Color", "GlamCo", 7.99,
     ["Castor Oil", "Shea Butter", "Vitamin E (Tocopherol)", "Beeswax",
      "Carnauba Wax", "Artificial Fragrance (Mixed)"],
     "Fragrance contains potential allergens. Moderate caution recommended."),

    ("PROD005", "Daily Cleanser Foam", "Cleanser", "ClearSkin", 9.99,
     ["Water", "Sodium Lauryl Sulfate (SLS)", "Cocamidopropyl Betaine",
      "Glycerin", "Allantoin", "Aloe Vera Extract"],
     "SLS-based cleanser — may disrupt skin barrier in sensitive or dark skin types."),

    ("PROD006", "Anti-Acne Spot Treatment", "Treatment", "ClearMax", 15.99,
     ["Water", "Benzoyl Peroxide", "Salicylic Acid", "Glycerin", "Allantoin"],
     "Strong actives — risk of PIH (post-inflammatory hyperpigmentation) on dark skin."),

    ("PROD007", "Gentle Micellar Water", "Cleanser", "SoftCleanse", 6.99,
     ["Water", "Glycerin", "Panthenol (Vitamin B5)", "Aloe Vera Extract",
      "Allantoin", "Sodium Hyaluronate"],
     "Very gentle, fragrance-free micellar cleanser. Highly compatible with dark skin."),

    ("PROD008", "Brightening Night Cream", "Moisturizer", "NightGlow", 18.99,
     ["Water", "Retinol (Vitamin A)", "Glycolic Acid", "Niacinamide",
      "Glycerin", "Shea Butter"],
     "High-risk for PIH in Fitzpatrick IV-VI due to retinol and AHA combination."),

    ("PROD009", "Mineral Sunscreen SPF50", "Sunscreen", "SunShield", 19.99,
     ["Water", "Zinc Oxide", "Titanium Dioxide", "Glycerin", "Ceramide NP",
      "Squalane", "Vitamin E (Tocopherol)", "Aloe Vera Extract"],
     "Pure mineral, no white cast (micronized). Highly recommended for dark skin."),

    ("PROD010", "Ultra Coverage Foundation", "Foundation", "CoverPro", 14.99,
     ["Water", "Mineral Oil (Unrefined)", "Talc (Uncoated)", "Dimethicone",
      "Artificial Fragrance (Mixed)", "Methylisothiazolinone (MIT)", "Parabens (Methylparaben)"],
     "Multiple concerning preservatives and unrefined mineral oil. High sensitivity risk."),

    ("PROD011", "Tinted Lip Balm Rose", "Lip Color", "NaturKiss", 5.99,
     ["Shea Butter", "Jojoba Oil", "Vitamin E (Tocopherol)", "Beeswax",
      "Castor Oil", "Aloe Vera Extract"],
     "Clean, fragrance-free lip balm. Very safe for all skin tones."),

    ("PROD012", "Professional Hair Relaxer", "Hair Treatment", "SmoothPro", 22.50,
     ["Sodium Hydroxide (High Conc)", "Thioglycolate (Ammonium)", "Mineral Oil (Unrefined)",
      "Petrolatum (Low Grade)", "Water"],
     "Chemical relaxer with lye. High risk of scalp burns and sensitization."),

    ("PROD013", "Colour Hair Dye Dark Brown", "Hair Color", "VividHue", 16.99,
     ["p-Phenylenediamine (PPD)", "Resorcinol", "Water", "Artificial Fragrance (Mixed)"],
     "PPD is the top contact allergen in hair dyes — HIGH risk for Black consumers."),

    ("PROD014", "Hydrating Essence Mist", "Toner/Mist", "AquaGlow", 11.99,
     ["Water", "Centella Asiatica Extract", "Hyaluronic Acid", "Green Tea Extract",
      "Panthenol (Vitamin B5)", "Allantoin", "Glycerin"],
     "Excellent anti-inflammatory mist. Ideal for Black skin prone to inflammation."),

    ("PROD015", "Retinol Eye Cream", "Eye Treatment", "YouthEye", 29.99,
     ["Water", "Retinol (Vitamin A)", "Caffeine", "Glycerin", "Ceramide NP",
      "Vitamin E (Tocopherol)", "Peptides"],
     "Retinol-based; moderate risk of irritation. Start slow on dark skin."),
]

products_df = pd.DataFrame(PRODUCTS, columns=[
    "product_id", "product_name", "category", "brand", "price_usd",
    "ingredients_list", "description"
])
products_df["ingredients_list"] = products_df["ingredients_list"].apply(lambda x: json.dumps(x))
products_df.to_csv(os.path.join(_PROCESSED_DIR, "products_catalog.csv"), index=False)
print(f"[✓] Saved products_catalog.csv — {len(products_df)} products")
