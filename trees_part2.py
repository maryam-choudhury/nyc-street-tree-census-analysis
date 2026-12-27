# trees_part2.py

import csv  
import matplotlib.pyplot as plt


# this is the cleaned file that came out of trees_part1.py
clean_csv_filename = "data/trees_clean.csv"

# summary file for borough-level health counts and percentages
borough_summary_filename = "results/borough_health_summary.csv"

# summary file for species-level health counts and percentages
species_summary_filename = "results/species_health_summary.csv"


# I am mostly expecting these three health labels, but I will not hard-crash
# if something else sneaks in I just will not compute percentages for it
EXPECTED_HEALTH_VALUES = ["Good", "Fair", "Poor"]


def load_clean_rows():
    
    # Reading trees_clean.csv into a list of dicts so I can reuse the same data
    # for multiple summaries without re-reading the file over and over.
    

    rows = []  # will keep all the tree rows in memory

    # opening the cleaned CSV from Part 1
    with open(clean_csv_filename, "r", encoding="utf-8") as infile:
        reader = csv.DictReader(infile)

   
        for row in reader:
            # tiny bit of cleanup so I do not fight trailing spaces later
            row["borough"] = (row.get("borough", "") or "").strip()
            row["health"] = (row.get("health", "") or "").strip()
            row["spc_common"] = (row.get("spc_common", "") or "").strip()

            rows.append(row)

    print(f"Loaded {len(rows)} cleaned tree rows from {clean_csv_filename}")
    return rows


def build_borough_health_summary(rows):
    """
    This dictionary will address, for each borough:
      - how many trees fall into each health bucket
      - total trees in that borough
      - percentages for each health bucket
    """

    # nested dict: borough  { "Good": count, "Fair": count, "Poor": count, "total": count }
    borough_counts = {}

    # walking through all the tree rows and tally things up by borough and health
    for row in rows:
        borough = row.get("borough", "")
        health = row.get("health", "")

        # skiping rows that are missing either of these, just to be safe
        if borough == "" or health == "":
            continue

        #should intiialize the inner dict for this borough the first time I see it
        if borough not in borough_counts:
            borough_counts[borough] = {
                "Good": 0,
                "Fair": 0,
                "Poor": 0,
                "total": 0,
            }

        # onlywill bump the health bucket if it is one of the ones I care about
        if health in EXPECTED_HEALTH_VALUES:
            borough_counts[borough][health] += 1

        # total still goes up for all Alive rows with a health value
        borough_counts[borough]["total"] += 1

    # now I want to actually write this to a CSV so I can make a stacked bar chart later
    with open(borough_summary_filename, "w", encoding="utf-8", newline="") as outfile:
        # columns I want in the final summary
        fieldnames = [
            "borough",
            "good_count",
            "fair_count",
            "poor_count",
            "total_alive",
            "pct_good",
            "pct_fair",
            "pct_poor",
        ]

        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()  # header row once at the top



        for borough in sorted(borough_counts.keys()):
            counts = borough_counts[borough]
            total = counts["total"]

            if total == 0:
                # if somehow a borough had no rows, just skip it
                continue

            # computing the percentages as simple rounded values (0–100)
            pct_good = round((counts["Good"] / total) * 100, 2)
            pct_fair = round((counts["Fair"] / total) * 100, 2)
            pct_poor = round((counts["Poor"] / total) * 100, 2)

            writer.writerow({
                "borough": borough,
                "good_count": counts["Good"],
                "fair_count": counts["Fair"],
                "poor_count": counts["Poor"],
                "total_alive": total,
                "pct_good": pct_good,
                "pct_fair": pct_fair,
                "pct_poor": pct_poor,
            })

    print(f"Wrote borough health summary to {borough_summary_filename}")


def get_top_species(rows, top_n=10):
    # Figuring out which species are the most common in the cleaned data.
    # I only want to chart a handful of them or the species chart will be chaos.

    # species_name -> count across the whole dataset
    species_counts = {}

    for row in rows:
        species = row.get("spc_common", "")

     

        if species == "":
            continue

        if species not in species_counts:
            species_counts[species] = 0

        species_counts[species] += 1

    # TODO: sort species by descending count so I can pick the top ones
    # NOTE: sorted() with key= and reverse=True is standard Python
	# i used this in the last project so just taking inspo from ther e
    sorted_species = sorted(
        species_counts.items(),
        key=lambda item: item[1],  
        reverse=True               # biggest first
    )

    # take the first top_n species names only
    top_species_names = [name for (name, count) in sorted_species[:top_n]]

    print(f"Top {len(top_species_names)} species (by count) picked for the species summary.")
    return top_species_names


def build_species_health_summary(rows, top_species_names):
    """
    Building a summary for just the most common species so I can make
    a cleaner chart focused on those instead of every rare tree type.
    """

    # structure: species -> { "Good": count, "Fair": count, "Poor": count, "total": count }
    species_health = {}

    # pre-populate the dict so that every chosen species has all the keys,
    # even if some buckets end up with zero
    for name in top_species_names:
        species_health[name] = {
            "Good": 0,
            "Fair": 0,
            "Poor": 0,
            "total": 0,
        }

    # walk the rows and tally health values for the top species only
    for row in rows:
        species = row.get("spc_common", "")
        health = row.get("health", "")

        if species == "" or health == "":
            continue

        # only care about species that made it into my top list
        if species not in species_health:
            continue

        if health in EXPECTED_HEALTH_VALUES:
            species_health[species][health] += 1
            species_health[species]["total"] += 1

    # writing the species summary out to a CSV file
    with open(species_summary_filename, "w", encoding="utf-8", newline="") as outfile:
        fieldnames = [
            "species_common",
            "good_count",
            "fair_count",
            "poor_count",
            "total_alive",
            "pct_good",
            "pct_fair",
            "pct_poor",
        ]

        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()

        # again, one row per species, sorted alphabetically just to keep things consistent
        for species in sorted(species_health.keys()):
            counts = species_health[species]
            total = counts["total"]

            if total == 0:
                # if somehow a top species ended up with zero Alive + health rows, I can skip it
                continue

            pct_good = round((counts["Good"] / total) * 100, 2)
            pct_fair = round((counts["Fair"] / total) * 100, 2)
            pct_poor = round((counts["Poor"] / total) * 100, 2)

            writer.writerow({
                "species_common": species,
                "good_count": counts["Good"],
                "fair_count": counts["Fair"],
                "poor_count": counts["Poor"],
                "total_alive": total,
                "pct_good": pct_good,
                "pct_fair": pct_fair,
                "pct_poor": pct_poor,
            })

    print(f"Wrote species health summary to {species_summary_filename}")

def make_borough_health_chart():
    """
    Group bar chart that shows for each borough,
    how the share of Good / Fair / Poor trees stacks up.
    Will use the borough_health_summary.csv file I just wrote.
    """

    boroughs = []    # holds the borough names in order
    pct_good = []    # percent of alive trees rated Good
    pct_fair = []    # percent of alive trees rated Fair
    pct_poor = []    # percent of alive trees rated Poor

    # reading the summary table that Part 2 already generated
    with open(borough_summary_filename, "r", encoding="utf-8") as infile:
        reader = csv.DictReader(infile)

        for row in reader:
            boroughs.append(row["borough"])
            pct_good.append(float(row.get("pct_good", "0") or "0"))
            pct_fair.append(float(row.get("pct_fair", "0") or "0"))
            pct_poor.append(float(row.get("pct_poor", "0") or "0"))

    # x positions for each borough’s bar group
    x_positions = list(range(len(boroughs)))
    width = 0.25  # how thick each bar is inside the group


    fig, ax = plt.subplots()

    # create three sets of bars and making them slightly shifted so they sit side-by-side
    x_good = [x - width for x in x_positions]   # left bars in the group
    x_fair = x_positions  # center bars
    x_poor = [x + width for x in x_positions]   # right bars in the group

    # Good bars
    ax.bar(x_good, pct_good, width=width, label="Good")

    # Fair bars
    ax.bar(x_fair, pct_fair, width=width, label="Fair")

    # Poor bars
    ax.bar(x_poor, pct_poor, width=width, label="Poor")

    # labeling the x-axis with borough names so the chart is readable
    ax.set_xticks(x_positions)
    ax.set_xticklabels(boroughs, rotation=45, ha="right")

    # axis labels + title so future-me remembers what I did here
    ax.set_xlabel("Borough")
    ax.set_ylabel("Percent of alive trees")
    ax.set_title("Street tree health by borough (Good / Fair / Poor share)")

    # legend to keep the three colors straight
    ax.legend()

    # reff is listed below
    fig.tight_layout()

    # save the chart to a PNG so I can drop it into slides later
    fig.savefig("figures/borough_health_chart.png", dpi=150)



def make_species_health_chart():
    """
    TODO: Building a simple bar chart for the top species, showing
    what share of their trees are in Good health.
    Am going to utillize the species_health_summary.csv file from Part 2.
    """

    species_names = []  # species labels across the x-axis
    pct_good = []       # percent of Good trees for each species

    # reading the species summary table from Part 2
    with open(species_summary_filename, "r", encoding="utf-8") as infile:
        reader = csv.DictReader(infile)

        for row in reader:
            species_names.append(row["species_common"])
            pct_good.append(float(row.get("pct_good", "0") or "0"))

    # x positions for each species bar
    x_positions = list(range(len(species_names)))

    fig, ax = plt.subplots()

    # one bar per species
    ax.bar(x_positions, pct_good)

    # labeling the x-axis with species names, rotated so they fit
    # Reff listed below
    ax.set_xticks(x_positions)
    ax.set_xticklabels(species_names, rotation=45, ha="right")

    # describing what the axes actually mean
    ax.set_xlabel("Species (common name)")
    ax.set_ylabel("Percent of alive trees in Good health")

    ax.set_title("Good-health share for top NYC street tree species")

    fig.tight_layout()
    fig.savefig("figures/species_health_chart.png", dpi=150)

def main():
    """
    Goals for Part 2:
      - load the cleaned data from Part 1
      - make a borough-level summary table
      - make a species-level summary table for the top species
    """

    rows = load_clean_rows()     # pull in trees_clean.csv
    build_borough_health_summary(rows)       # write borough_health_summary.csv

    top_species_names = get_top_species(rows)  # find the most common species
    build_species_health_summary(rows, top_species_names)  # write species_health_summary.csv

    make_borough_health_chart()   # bar chart of Good/Fair/Poor share by borough
    make_species_health_chart()       # bar chart of % Good for the top species

    print("Part 2 summaries and charts are ready.")


if __name__ == "__main__":
    main()


# Reffs / where I borrowed ideas:
# project2_p2_choudhury.py  - used the same "tally things up with nested dicts" pattern
#                             when I counted borough + health combinations here.
# project2_extra_choudhury.py - similar idea of filtering rows before counting and
#                               focusing only on values I actually care about.
# project2_p1_choudhury.py  - followed the same general flow of reading a CSV once
#                             and keeping a list of dicts in memory for later steps.
# project1_p1_choudhury.py  - kept the style of using small helper functions instead
#                             of stuffing everything into one giant main block.
# project1_p2_choudhury.py  - reused the "build a small summary table and then write
#                             it back out with csv.DictWriter" approach for the output.
# https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.tight_layout.html
# https://stackoverflow.com/questions/68048192/how-can-you-rotate-a-barplot-in-matplotlib
