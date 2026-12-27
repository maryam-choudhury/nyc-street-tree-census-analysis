# trees_part1.py
#
# Part 1 - take the huge 2015 NYC street tree census CSV and turn it into:
#   1) a smaller CSV with just the fields I actually care about
#   2) an XML file where each <tree> is one row from that cleaned CSV
#
# This is basically the transformation I said I would do in Part 0:
# cleaning and trimming the street tree data so that later parts
# can focus on health/borough/species questions instead of raw noise.

import csv                 
from lxml import etree     # same library I used in project2_p3 for XML work


# input file from NYC Open Data; run from the repository root
csv_filename = "data/2015_Street_Tree_Census_-_Tree_Data.csv"

# output file where I keep a slimmed-down version of the tree data
clean_csv_filename = "data/trees_clean.csv"

# XML file that will mirror the cleaned CSV but in a tree structure
xml_filename = "data/trees.xml"


# columns I want to keep from the original CSV
# keeping this as a list so it is easy to tweak without digging into the loop
keep_fields = [
    "tree_id",     # unique id for the tree
    "borough",     # borough name (Manhattan, Queens, etc.)
    "status",      # Alive / Dead / Stump
    "health",      # Good / Fair / Poor
    "spc_common",  # common species name
    "spc_latin",   # latin species name
    "tree_dbh",    # trunk diameter at breast height (inches)
    "latitude",    # lat coordinate
    "longitude",   # lon coordinate
]


def load_and_filter_rows():
 
    # Reading the full CSV and keeping only the rows that match my filters.
    # Returns a list of cleaned row dicts (with only the keep_fields).
    

    # will hold the cleaned rows I decided to keep
    cleaned_rows = []

    total_rows = 0   # how many rows I saw in the original file
    kept_rows = 0    # how many rows made it through my filters

    # open 
    with open(csv_filename, "r", encoding="utf-8") as infile:
        reader = csv.DictReader(infile)

        # loop over every row from the census
        for row in reader:
            total_rows += 1

            # strip off  spacing just in case
            status = (row.get("status", "") or "").strip()
            health = (row.get("health", "") or "").strip()

            # only care about living trees with a recorded health value
            if status != "Alive":
                continue
            if health == "":
                continue

            # build a smaller row that only has the fields listed in keep_fields
            small_row = {}

            for field in keep_fields:
                # use get() so it does not explode if a column is missing
                value = row.get(field, "")
                if value is None:
                    value = ""
                small_row[field] = value

            cleaned_rows.append(small_row)
            kept_rows += 1

    # quick summary so I know the filtering did something reasonable
    print(f"Read {total_rows} rows from {csv_filename}")
    print(f"Kept {kept_rows} living trees with health info")

    return cleaned_rows


def write_clean_csv(cleaned_rows):
    
    #Goal is to save the filtered data into trees_clean.csv so I have a trimmed CSV
    # will reuse for Parts 2 and 3.
    

    # open the new CSV and write out the header + all cleaned rows
    with open(clean_csv_filename, "w", encoding="utf-8", newline="") as outfile:
        writer = csv.DictWriter(outfile, fieldnames=keep_fields)

        # header line once
        writer.writeheader()

        #  each row from the cleaned list
        for row in cleaned_rows:
            writer.writerow(row)

    print(f"Wrote {len(cleaned_rows)} rows to {clean_csv_filename}")


def build_xml_from_rows(cleaned_rows):
    
    # Goal is: Take the cleaned row list and turn it into an XML tree.
    # Each <tree> node corresponds to one row in trees_clean.csv.
  

    # root of the XML document  container for all tree entries
    root = etree.Element("trees")

    # loop over each cleaned row and create one <tree> element
    for row in cleaned_rows:
        tree_id = (row.get("tree_id", "") or "").strip()

        # main <tree> element, store the id as an attribute
        tree_el = etree.SubElement(root, "tree", id=tree_id)

        # text children for borough, status, and health
        borough_el = etree.SubElement(tree_el, "borough")
        borough_el.text = row.get("borough", "")

        status_el = etree.SubElement(tree_el, "status")
        status_el.text = row.get("status", "")

        health_el = etree.SubElement(tree_el, "health")
        health_el.text = row.get("health", "")

        # species info as a separate element with attributes
	# This format will hopeuflly just make the part four analysis easier 
        species_el = etree.SubElement(tree_el, "species")
        # fall back to ‘unknown" if the dataset is missing a name
        common_name = (row.get("spc_common", "") or "").strip() or "unknown"
        latin_name = (row.get("spc_latin", "") or "").strip() or "unknown"

        species_el.set("common", common_name)
        species_el.set("latin", latin_name)

        # diameter as its own element, and the "inches" assumption WILL BE explicit
        diam_el = etree.SubElement(tree_el, "diameter")
        diam_el.set("unit", "inches")
        diam_el.text = (row.get("tree_dbh", "") or "").strip()

        # nested location element to hold coordinates
        location_el = etree.SubElement(tree_el, "location")

        lat_el = etree.SubElement(location_el, "latitude")
        lat_el.text = (row.get("latitude", "") or "").strip()

        lon_el = etree.SubElement(location_el, "longitude")
        lon_el.text = (row.get("longitude", "") or "").strip()

    # wrapingthe root element in an ElementTree so I can write it to disk nicely
    tree_doc = etree.ElementTree(root)

    # write the XML out with a declaration and pretty formatting
    tree_doc.write(
        xml_filename,
        encoding="utf-8",
        xml_declaration=True,
        pretty_print=True  # this is same style I used in project2_p3_choudhury.py so i was reff-ing that
    )

    print(f"Wrote XML version to {xml_filename}")


def main():
    """
    Glue all the steps together:
    1) load and filter
    2) write a cleaned CSV
    3) write an XML file from the same cleaned rows
    """

    cleaned_rows = load_and_filter_rows()
    write_clean_csv(cleaned_rows)
    build_xml_from_rows(cleaned_rows)

    # sanity check:D
    print("Part 1 transformation complete.")


if __name__ == "__main__":
    main()


# Reffs / where I borrowed patterns:
# project2_p1_choudhury.py  - used the same idea of reading a CSV with csv.DictReader
#                             and then writing out a new text file line by line.
# project2_p3_choudhury.py  - copied the overall pattern for building an XML tree
#                             with etree.Element / SubElement and writing it out.
# project1_p1_choudhury.py  - followed the same general flow of reading a big source file
#                             and then writing a cleaned version to a new file at the end.
# project1_p2_choudhury.py  - reused the "small helper that builds a trimmed row" idea
#                             when I built the small_row dictionary inside the loop.
# wk11_ex01_choudhury.py    - the whole "looping over data and spitting out XML tags"
#                             is the same basic move, just with tree rows instead of JSON keys.
