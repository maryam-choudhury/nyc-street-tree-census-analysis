# trees_part3.py


import csv 


# summary files from Part 2
borough_summary_filename = "results/borough_health_summary.csv"
species_summary_filename = "results/species_health_summary.csv"

# cleaned file from Part 1 (for the biodiversity check)
clean_csv_filename = "data/trees_clean.csv"

# text file where I will dump a readable write-up of the findings
findings_filename = "results/part3_findings.txt"


def load_borough_summary():
    # Read borough_health_summary.csv into a list of dicts

    borough_rows = []  # keep one dict per borough

    with open(borough_summary_filename, "r", encoding="utf-8") as infile:
        reader = csv.DictReader(infile)

        for row in reader:
            # converting the numeric fields from strings to floats/ints so I can compare them
            row["good_count"] = int(row.get("good_count", "0") or "0")
            row["fair_count"] = int(row.get("fair_count", "0") or "0")
            row["poor_count"] = int(row.get("poor_count", "0") or "0")
            row["total_alive"] = int(row.get("total_alive", "0") or "0")

            row["pct_good"] = float(row.get("pct_good", "0") or "0")
            row["pct_fair"] = float(row.get("pct_fair", "0") or "0")
            row["pct_poor"] = float(row.get("pct_poor", "0") or "0")

            borough_rows.append(row)

    print(f"Loaded {len(borough_rows)} borough rows from {borough_summary_filename}")
    return borough_rows


def load_species_summary():
    # Goal is to read species_health_summary.csv into a list of dicts.
    

    species_rows = []  # one dict per species

    with open(species_summary_filename, "r", encoding="utf-8") as infile:
        reader = csv.DictReader(infile)

        for row in reader:
            row["good_count"] = int(row.get("good_count", "0") or "0")
            row["fair_count"] = int(row.get("fair_count", "0") or "0")
            row["poor_count"] = int(row.get("poor_count", "0") or "0")
            row["total_alive"] = int(row.get("total_alive", "0") or "0")

            row["pct_good"] = float(row.get("pct_good", "0") or "0")
            row["pct_fair"] = float(row.get("pct_fair", "0") or "0")
            row["pct_poor"] = float(row.get("pct_poor", "0") or "0")

            species_rows.append(row)

    print(f"Loaded {len(species_rows)} species rows from {species_summary_filename}")
    return species_rows


def analyze_borough_health(borough_rows):
    """
    Goal is to figure out which borough has the highest and lowest share of trees
    in “Good” health, and how big that gap is.
    """

    # starting out with placeholders so I have something to compare against
    best_borough = None
    worst_borough = None

    # walking through the borough rows and track the extremes for pct_good
    for row in borough_rows:
        if best_borough is None or row["pct_good"] > best_borough["pct_good"]:
            best_borough = row

        if worst_borough is None or row["pct_good"] < worst_borough["pct_good"]:
            worst_borough = row

    # computing the spread between best and worst in percentage points
    gap = best_borough["pct_good"] - worst_borough["pct_good"]

     # Here I am pytting out a quick console summary so I can see my data right away
    print(" ----Borough health comparison---- " )
    print(f"Highest % Good: {best_borough['borough']} ({best_borough['pct_good']}%)")
    print(f"Lowest % Good: {worst_borough['borough']} ({worst_borough['pct_good']}%)")
    print(f"Gap between top and bottom: {round(gap, 2)} percentage points")
    print()

    # returning a small dict so I can reuse this in the written summary later
    return {
        "best": best_borough,
        "worst": worst_borough,
        "gap": gap,
    }


def analyze_species_health(species_rows):
    """
    Goal: Within the top species group (from Part 2), want to find which ones have
    the highest and lowest share of trees in Good health.
    """

    best_species = None
    worst_species = None

    for row in species_rows:
        # ignore species with very tiny totals so I do not overreact to weird edge cases
        total = row["total_alive"]
        if total == 0:
            continue

        if best_species is None or row["pct_good"] > best_species["pct_good"]:
            best_species = row

        if worst_species is None or row["pct_good"] < worst_species["pct_good"]:
            worst_species = row

    print("~~~ Species health comparison (top group) ~~~")
    if best_species is not None and worst_species is not None:
        print(f"Highest % Good: {best_species['species_common']} ({best_species['pct_good']}%)")
        print(f"Lowest % Good: {worst_species['species_common']} ({worst_species['pct_good']}%)")
        print()
    else:
        print("Not enough species data to compare.")
        print()

    return {
        "best": best_species,
        "worst": worst_species,
    }


def analyze_biodiversity_by_borough():
    """
    Insight into:
    how many distinct species
    show up in each borough, and how that lines up with tree counts.
    """

    # borough  {"species_set": set(), "tree_count": int}
    boro_stats = {}

    # TODO: plan to  the cleaned CSV from Part 1 so I have all the individual trees again
    with open(clean_csv_filename, "r", encoding="utf-8") as infile:
        reader = csv.DictReader(infile)

        for row in reader:
            borough = (row.get("borough", "") or "").strip()
            species = (row.get("spc_common", "") or "").strip()

            if borough == "":
                continue  # I need a borough label to do anything

            if borough not in boro_stats:
                # set() reff listed below 
                boro_stats[borough] = {"species_set": set(), "tree_count": 0}

            # only add non-blank species names to the set
            if species != "":
                boro_stats[borough]["species_set"].add(species)

            # bump the tree count for this borough
            boro_stats[borough]["tree_count"] += 1

    # now I want to convert the sets into counts so I can sort and compare
    # structure: borough {"unique_species": x, "tree_count": y}
    boro_summary = {}

    for borough, stats in boro_stats.items():
        unique_species_count = len(stats["species_set"])
        tree_count = stats["tree_count"]

        boro_summary[borough] = {
            "unique_species": unique_species_count,
            "tree_count": tree_count,
        }

    # When revising this analysis, I realized my original code only kept the first
    # borough it found with the highest or lowest species count.
    # I now find those counts first and keep all boroughs that match them.
    most_count = max(stats["unique_species"] for stats in boro_summary.values())
    least_count = min(stats["unique_species"] for stats in boro_summary.values())

    most_diverse = []
    least_diverse = []

    print("=== Street tree species richness by borough ===")
    for borough in sorted(boro_summary):
        stats = boro_summary[borough]
        print(f"{borough}: {stats['unique_species']} recorded species labels "
              f"across {stats['tree_count']} trees")
        if stats["unique_species"] == most_count:
            most_diverse.append(borough)
        if stats["unique_species"] == least_count:
            least_diverse.append(borough)

    print(f"Highest richness ({most_count}): {', '.join(most_diverse)}")
    print(f"Lowest richness ({least_count}): {', '.join(least_diverse)}")
    print()

    return {
        "boro_summary": boro_summary,
        "most_diverse": most_diverse,
        "least_diverse": least_diverse,
        "most_count": most_count,
        "least_count": least_count,
    }


def write_findings_file(
    borough_health_results,
    species_health_results,
    biodiversity_results,
):
    """
    I thought it would be less confusing if I anticipated what the different outcomes would be and 
    inserted the results into the potential outcomes
    essentially generating
    a short write-up for Part 3.
    """

    with open(findings_filename, "w", encoding="utf-8") as outfile:
        # section 1 – borough health
        best_b = borough_health_results["best"]
        worst_b = borough_health_results["worst"]
        gap = round(borough_health_results["gap"], 2)

        outfile.write("Borough-level tree health snapshot\n")
        outfile.write("---------------------------------\n")

        outfile.write(
            f"In the citywide street tree data, {best_b['borough']} has the highest share of trees rated Good "
            f"at about {best_b['pct_good']} percent of its alive trees. "
        )
        outfile.write(
            f"On the other end, {worst_b['borough']} has the lowest share of Good trees at around {worst_b['pct_good']} percent. "
        )
        outfile.write(
            f"That means there is roughly a {gap} percentage point gap in Good health between the strongest and weakest boroughs.\n\n"
        )

        outfile.write(
            "This does not automatically prove anything about why those differences exist, "
            "but it does show differences in the recorded condition of living street trees across boroughs.\n\n"
        )

        # section 2 – species health
        outfile.write("Species-level patterns in tree health\n")
        outfile.write("-------------------------------------\n")

        best_s = species_health_results["best"]
        worst_s = species_health_results["worst"]

        if best_s is not None and worst_s is not None:
            outfile.write(
                f"Looking at the most common street tree species, {best_s['species_common']} stands out with the highest share "
                f"of trees in Good health at about {best_s['pct_good']} percent. "
            )
            outfile.write(
                f"On the other side, {worst_s['species_common']} has the lowest share of Good ratings in this top-species group, "
                f"at roughly {worst_s['pct_good']} percent.\n\n"
            )

            outfile.write(
                "These differences raise questions about how species respond to urban conditions. "
                "This comparison does not establish resilience or the effects of heat, salt, or soil compaction. "
                "Age, planting locations, and maintenance could also help explain the patterns.\n\n"
            )
        else:
            outfile.write(
                "The species summary did not have enough usable data to compare species-level health in a meaningful way.\n\n"
            )

        # section 3 - species richness, including all ties
        outfile.write("Street tree species richness by borough\n")
        outfile.write("--------------------------------------\n")

        for borough in sorted(biodiversity_results["boro_summary"]):
            stats = biodiversity_results["boro_summary"][borough]
            outfile.write(f"{borough}: {stats['unique_species']} recorded species labels "
                          f"across {stats['tree_count']} trees.\n")

        highest = ", ".join(biodiversity_results["most_diverse"])
        lowest = ", ".join(biodiversity_results["least_diverse"])
        outfile.write(f"\nHighest richness ({biodiversity_results['most_count']}): {highest}.\n")
        outfile.write(f"Lowest richness ({biodiversity_results['least_count']}): {lowest}.\n\n")
        outfile.write(
            "This count uses distinct nonblank common names in the cleaned dataset. "
            "Species richness is only one part of biodiversity. It does not measure "
            "how evenly trees are distributed among species, and boroughs have different "
            "numbers of recorded trees. I would need more information to compare resilience.\n\n"
        )

        outfile.write("Further questions\n")
        outfile.write("-----------------\n")
        outfile.write(
            "Together, these comparisons raise questions about environmental justice "
            "and maintenance priorities. I would want to examine neighborhood-level tree "
            "coverage and demographic information before drawing conclusions about equity.\n"
        )

    print(f"Wrote findings summary to {findings_filename}")


def main():
    """
    Bring everything together for Part 3:
      - load summaries from Part 2
      - compute borough and species comparisons
      - do a quick biodiversity check with the full cleaned CSV
      - write a findings text file that pulls it all together
    """

    borough_rows = load_borough_summary()
    species_rows = load_species_summary()

    borough_health_results = analyze_borough_health(borough_rows)
    species_health_results = analyze_species_health(species_rows)
    biodiversity_results = analyze_biodiversity_by_borough()

    write_findings_file(
        borough_health_results,
        species_health_results,
        biodiversity_results,
    )

    print("Part 3 analysis complete.")


if __name__ == "__main__":
    main()


# Reffs / where I borrowed ideas:
# project2_p2_choudhury.py:  same general pattern of using nested maps and then
#                              scanning for max/min values when summarizing data
# project2_p4_choudhury.py: used the idea of producing a separate text output file
#                              that explains what the program discovered.
# project1_p2_choudhury.py : reused the idea of converting numeric string fields
#                              into ints/floats right after reading a CSV, so the
#                              rest of the code can just treat them as numbers.
# project1_p2_choudhury.py:  set() funciton reff  https://www.w3schools.com/python/python_sets.asp
