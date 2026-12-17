# -*- coding: utf-8 -*-
"""Environmental Justice Assessment: Harris County, Texas.

Author: Md. Akhiruzzaman Bin Altab
Email: atik1785@iastate.edu
Project completion date: 13 December 2026
Course: URP 5560 - GIS Programming and Automation
Software: ArcGIS Pro 3.6.0

Overview:
    Automates census tract socioeconomic indicator processing, vulnerability
    scoring, industrial facility proximity analysis, combined environmental
    justice screening, quality assurance, CSV reporting, and optional chart
    export using 2024 ACS, TIGER and EPA TRI data. Final poster maps were
    created manually in ArcGIS Pro and are not exported by this toolbox.
"""

import arcpy
import os
import csv
import logging
from datetime import datetime


class Toolbox:
    def __init__(self):
        """Define the toolbox (the name of the toolbox is the name of the
        .pyt file)."""
        self.label = "Environmental Justice Assessment"
        self.alias = "environmentaljustice"

        # List of tool classes associated with this toolbox
        self.tools = [EnvironmentalJusticeAssessment]


class EnvironmentalJusticeAssessment:
    def __init__(self):
        """Define the tool (tool name is the name of the class)."""
        self.label = "Environmental Justice Screening"
        self.description = "Assess socioeconomic vulnerability and industrial proximity."

    def getParameterInfo(self):
        """Define the tool parameters."""
        project_folder = arcpy.Parameter(
            displayName="Project Root Folder",
            name="project_folder",
            datatype="DEFolder",
            parameterType="Required",
            direction="Input"
        )

        project_folder.value = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )

        export_charts = arcpy.Parameter(
            displayName="Export Charts",
            name="export_charts",
            datatype="GPBoolean",
            parameterType="Optional",
            direction="Input"
        )

        export_charts.value = False

        return [project_folder, export_charts]

    def isLicensed(self):
        """Set whether the tool is licensed to execute."""
        return True

    def updateParameters(self, parameters):
        """Modify the values and properties of parameters before internal
        validation is performed.  This method is called whenever a parameter
        has been changed."""
        return

    def updateMessages(self, parameters):
        """Validate the project folder structure."""

        project_folder = parameters[0].valueAsText

        if project_folder:
            required_folders = [
                "01_Raw_Data",
                "02_Data_Documentation",
                "03_Processed_Data",
                "04_Python_Scripts",
                "05_ArcGIS_Project",
                "06_Outputs"
            ]

            missing_folders = []

            for folder in required_folders:
                folder_path = os.path.join(project_folder, folder)

                if not os.path.isdir(folder_path):
                    missing_folders.append(folder)

            if missing_folders:
                parameters[0].setErrorMessage(
                    "Missing required folders: "
                    + ", ".join(missing_folders)
                )

        return


    def execute(self, parameters, messages):
        """Initialize the project environment."""

        logger = None
        file_handler = None
        previous_overwrite = arcpy.env.overwriteOutput

        try:
            project_folder = parameters[0].valueAsText

            arcpy.env.overwriteOutput = False

            # Define portable project paths
            raw_data = os.path.join(
                project_folder, "01_Raw_Data"
            )

            documentation = os.path.join(
                project_folder, "02_Data_Documentation"
            )

            processed_data = os.path.join(
                project_folder, "03_Processed_Data"
            )

            python_scripts = os.path.join(
                project_folder, "04_Python_Scripts"
            )

            arcgis_project = os.path.join(
                project_folder, "05_ArcGIS_Project"
            )

            outputs = os.path.join(
                project_folder, "06_Outputs"
            )

            # Prepare logging early so validation failures can be recorded.
            if not os.path.isdir(outputs):
                raise ValueError("Required output root folder is missing: " + outputs)
            logs_folder = os.path.join(outputs, "Logs")
            os.makedirs(logs_folder, exist_ok=True)

            # Initialize execution logging
            arcpy.AddMessage(
                "Initializing execution logging..."
            )

            timestamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S_%f"
            )

            log_file = os.path.join(
                logs_folder,
                f"EJ_Execution_{timestamp}.log"
            )

            # Configure a dedicated execution logger
            logger = logging.getLogger("EnvironmentalJustice." + timestamp)

            logger.setLevel(logging.INFO)
            logger.propagate = False

            # Configure the log file handler
            file_handler = logging.FileHandler(
                log_file,
                mode="a",
                encoding="utf-8"
            )

            formatter = logging.Formatter(
                "%(asctime)s | %(levelname)s | %(message)s"
            )

            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)

            logger.info("Environmental Justice Screening")
            logger.info("Project root: %s", project_folder)
            arcpy.AddMessage("Execution log: " + log_file)
            arcpy.AddMessage("Execution logging initialized successfully.")

            # Display project paths
            arcpy.AddMessage("Project initialization started.")
            arcpy.AddMessage("Project Root: " + project_folder)
            arcpy.AddMessage("Raw Data: " + raw_data)
            arcpy.AddMessage("Documentation: " + documentation)
            arcpy.AddMessage("Processed Data: " + processed_data)
            arcpy.AddMessage("Python Scripts: " + python_scripts)
            arcpy.AddMessage("ArcGIS Project: " + arcgis_project)
            arcpy.AddMessage("Outputs: " + outputs)

            arcpy.AddMessage("Project paths initialized successfully.")


            # Define input dataset paths
            acs_folder = os.path.join(raw_data, "ACS_2024")
            tri_folder = os.path.join(raw_data, "EPA_TRI_2024")
            tiger_folder = os.path.join(raw_data, "TIGER_2024")

            tract_shapefile = os.path.join(
                tiger_folder,
                "tl_2024_48_tract",
                "tl_2024_48_tract.shp"
            )

            poverty_csv = os.path.join(
                acs_folder,
                "B17001",
                "ACSDT5Y2024.B17001-Data.csv"
            )

            education_csv = os.path.join(
                acs_folder,
                "B15003",
                "ACSDT5Y2024.B15003-Data.csv"
            )

            language_csv = os.path.join(
                acs_folder,
                "C16002",
                "ACSDT5Y2024.C16002-Data.csv"
            )

            rent_burden_csv = os.path.join(
                acs_folder,
                "B25070",
                "ACSDT5Y2024.B25070-Data.csv"
            )

            tri_csv = os.path.join(
                tri_folder,
                "2024_tx.csv"
            )

            # Organize input datasets in a dictionary
            input_datasets = {
                "Census Tracts": tract_shapefile,
                "Poverty": poverty_csv,
                "Education": education_csv,
                "Language": language_csv,
                "Rent Burden": rent_burden_csv,
                "TRI Facilities": tri_csv
            }

            # Display configured input datasets
            arcpy.AddMessage("Input dataset configuration:")

            for dataset_name, dataset_path in input_datasets.items():
                arcpy.AddMessage(
                    dataset_name + ": " +
                    os.path.relpath(dataset_path, project_folder)
                )

            arcpy.AddMessage("Input dataset paths configured successfully.")


            # Validate input dataset existence
            arcpy.AddMessage("Validating input datasets...")

            missing_datasets = []

            for dataset_name, dataset_path in input_datasets.items():

                if dataset_path.lower().endswith(".shp"):
                    exists = arcpy.Exists(dataset_path)
                else:
                    exists = os.path.isfile(dataset_path)

                if exists:
                    arcpy.AddMessage(
                        "[PASS] " + dataset_name
                    )
                else:
                    missing_datasets.append(dataset_name)

                    arcpy.AddError(
                        "[MISSING] " + dataset_name +
                        ": " + dataset_path
                    )

            # Stop execution if any required input is missing
            if missing_datasets:
                raise ValueError("Missing required datasets: " + ", ".join(missing_datasets))

            arcpy.AddMessage(
                "All required input datasets are available."
            )



            # Define required input fields
            required_fields = {
                "Census Tracts": [
                    "GEOID",
                    "STATEFP",
                    "COUNTYFP"
                ],

                "Poverty": [
                    "GEO_ID",
                    "B17001_001E",
                    "B17001_002E"
                ],

                "Education": ["GEO_ID"] + [
                    f"B15003_{i:03d}E"
                    for i in range(1, 17)
                ],

                "Language": [
                    "GEO_ID",
                    "C16002_001E",
                    "C16002_004E",
                    "C16002_007E",
                    "C16002_010E",
                    "C16002_013E"
                ],

                "Rent Burden": [
                    "GEO_ID",
                    "B25070_001E",
                    "B25070_007E",
                    "B25070_008E",
                    "B25070_009E",
                    "B25070_010E",
                    "B25070_011E"
                ],

                "TRI Facilities": [
                    "1. YEAR",
                    "2. TRIFD",
                    "4. FACILITY NAME",
                    "5. STREET ADDRESS",
                    "6. CITY",
                    "7. COUNTY",
                    "8. ST",
                    "9. ZIP",
                    "12. LATITUDE",
                    "13. LONGITUDE",
                    "14. HORIZONTAL DATUM"
                ]
            }

            # Validate required fields
            arcpy.AddMessage("Validating required fields...")

            field_errors = []

            for dataset_name, dataset_path in input_datasets.items():

                if dataset_path.lower().endswith(".shp"):

                    actual_fields = [
                        field.name
                        for field in arcpy.ListFields(dataset_path)
                    ]

                else:

                    with open(
                        dataset_path,
                        "r",
                        encoding="utf-8-sig",
                        newline=""
                    ) as csv_file:

                        reader = csv.reader(csv_file)
                        actual_fields = next(reader, [])

                missing_fields = [
                    field
                    for field in required_fields[dataset_name]
                    if field not in actual_fields
                ]

                if missing_fields:

                    error_message = (
                        dataset_name + ": " +
                        ", ".join(missing_fields)
                    )

                    field_errors.append(error_message)

                    arcpy.AddError(
                        "[MISSING FIELDS] " + error_message
                    )

                else:

                    arcpy.AddMessage(
                        f"[PASS] {dataset_name}: "
                        f"{len(required_fields[dataset_name])} "
                        "required fields verified."
                    )

            # Stop execution if required fields are missing
            if field_errors:
                raise ValueError("Required field validation failed: " + "; ".join(field_errors))

            arcpy.AddMessage(
                "All required fields validated successfully."
            )



            # Define output subfolders
            tables_folder = os.path.join(outputs, "Tables")
            charts_folder = os.path.join(outputs, "Charts")
            maps_folder = os.path.join(outputs, "Maps")
            logs_folder = os.path.join(outputs, "Logs")

            output_folders = {
                "Tables": tables_folder,
                "Charts": charts_folder,
                "Maps": maps_folder,
                "Logs": logs_folder
            }

            # Prepare output directories
            arcpy.AddMessage("Preparing output folders...")

            for folder_name, folder_path in output_folders.items():

                if os.path.isdir(folder_path):

                    arcpy.AddMessage(
                        "[EXISTS] " + folder_name
                    )

                else:

                    os.makedirs(
                        folder_path,
                        exist_ok=True
                    )

                    arcpy.AddMessage(
                        "[CREATED] " + folder_name
                    )

            arcpy.AddMessage(
                "All output folders are ready."
            )



            # Define the working file geodatabase
            gdb_name = "Environmental_Justice_2024.gdb"

            working_gdb = os.path.join(
                processed_data,
                gdb_name
            )

            # Create or reuse the working geodatabase
            arcpy.AddMessage(
                "Preparing working geodatabase..."
            )

            if arcpy.Exists(working_gdb):

                arcpy.AddMessage(
                    "[EXISTS] " + gdb_name
                )

            else:

                create_file_g_d_b_result = arcpy.management.CreateFileGDB(
                    processed_data,
                    gdb_name
                )

                arcpy.AddMessage(
                    "[CREATED] " + gdb_name
                )

            # Verify the working geodatabase
            if not arcpy.Exists(working_gdb):

                arcpy.AddError(
                    "Working geodatabase is unavailable."
                )

                raise RuntimeError("Working geodatabase is unavailable.")

            arcpy.AddMessage(
                "Working geodatabase is ready."
            )



            # Configure safe rerun behavior
            arcpy.AddMessage(
                "Configuring safe rerun behavior..."
            )


            arcpy.AddMessage(
                "Automatic output overwrite: Disabled"
            )

            arcpy.AddMessage(
                "Existing folders and geodatabase will be reused."
            )

            arcpy.AddMessage(
                "Raw input datasets will remain unchanged."
            )

            arcpy.AddMessage(
                "Safe rerun configuration completed."
            )
            logger.info("Working geodatabase: %s", working_gdb)
            logger.info("All required input datasets and fields validated.")
            logger.info("All output folders are ready.")
            logger.info("Safe rerun configuration completed.")
            logger.info("Project initialization completed successfully.")
            arcpy.AddMessage("Project initialization completed successfully.")


            # S3.03.01 - Identify Harris County Census Tracts

            arcpy.AddMessage(
                "Identifying Harris County Census Tracts..."
            )

            state_field = arcpy.AddFieldDelimiters(
                tract_shapefile, "STATEFP"
            )

            county_field = arcpy.AddFieldDelimiters(
                tract_shapefile, "COUNTYFP"
            )

            harris_sql = (
                f"{state_field} = '48' AND "
                f"{county_field} = '201'"
            )

            arcpy.AddMessage(
                "Selection expression: " + harris_sql
            )

            # Create a temporary feature layer
            harris_layer = arcpy.management.MakeFeatureLayer(
                tract_shapefile,
                "Harris_Tracts_Selection",
                harris_sql
            ).getOutput(0)

            try:
                # Count selected Census Tracts
                harris_count = int(
                    arcpy.management.GetCount(harris_layer)[0]
                )

                if harris_count == 0:
                    raise ValueError(
                        "No Harris County Census Tracts found."
                    )

                arcpy.AddMessage(
                    f"Harris County Census Tracts: {harris_count}"
                )

                logger.info(
                    "Harris County Census Tracts: %s",
                    harris_count
                )

                arcpy.AddMessage(
                    "Harris County tract identification completed."
                )


                # S3.03.02 - Extract Harris County Census Tracts

                arcpy.AddMessage(
                    "Extracting Harris County Census Tracts..."
                )

                harris_tracts = os.path.join(
                    working_gdb,
                    "Harris_Census_Tracts_2024"
                )

                if arcpy.Exists(harris_tracts):

                    arcpy.AddMessage(
                        "[EXISTS] Harris_Census_Tracts_2024"
                    )

                    logger.info(
                        "Existing Harris County feature class found."
                    )

                else:

                    copy_features_result = arcpy.management.CopyFeatures(
                        harris_layer,
                        harris_tracts
                    )

                    arcpy.AddMessage(
                        "[CREATED] Harris_Census_Tracts_2024"
                    )

                    logger.info(
                        "Harris County feature class created: %s",
                        harris_tracts
                    )

                arcpy.AddMessage(
                    "Harris County tract extraction completed."
                )



                # S3.03.03 - Verify Extracted Tract Count

                arcpy.AddMessage(
                    "Verifying extracted Census Tract count..."
                )

                expected_tract_count = 1115

                extracted_tract_count = int(
                    arcpy.management.GetCount(
                        harris_tracts
                    )[0]
                )

                arcpy.AddMessage(
                    f"Expected tract count: {expected_tract_count}"
                )

                arcpy.AddMessage(
                    f"Extracted tract count: {extracted_tract_count}"
                )

                if extracted_tract_count != expected_tract_count:

                    raise ValueError(
                        f"Census Tract count mismatch. "
                        f"Expected {expected_tract_count}, "
                        f"found {extracted_tract_count}."
                    )

                logger.info(
                    "Extracted tract count verified: %s",
                    extracted_tract_count
                )

                arcpy.AddMessage(
                    "[PASS] Extracted Census Tract count verified."
                )


                # S3.03.04 - Validate GEOID Uniqueness

                arcpy.AddMessage(
                    "Validating Census Tract GEOIDs..."
                )

                geoid_values = set()

                missing_geoid_count = 0
                invalid_geoid_count = 0
                duplicate_geoid_count = 0

                with arcpy.da.SearchCursor(
                    harris_tracts,
                    ["GEOID"]
                ) as cursor:

                    for row in cursor:

                        geoid = row[0]

                        if geoid is None or geoid == "":
                            missing_geoid_count += 1
                            continue

                        if (
                            len(geoid) != 11
                            or not geoid.isdigit()
                            or not geoid.startswith("48201")
                        ):
                            invalid_geoid_count += 1

                        if geoid in geoid_values:
                            duplicate_geoid_count += 1

                        else:
                            geoid_values.add(geoid)

                unique_geoid_count = len(geoid_values)

                arcpy.AddMessage(
                    f"Unique GEOIDs: {unique_geoid_count}"
                )

                arcpy.AddMessage(
                    f"Missing GEOIDs: {missing_geoid_count}"
                )

                arcpy.AddMessage(
                    f"Invalid GEOIDs: {invalid_geoid_count}"
                )

                arcpy.AddMessage(
                    f"Duplicate GEOIDs: {duplicate_geoid_count}"
                )

                if (
                    missing_geoid_count > 0
                    or invalid_geoid_count > 0
                    or duplicate_geoid_count > 0
                    or unique_geoid_count != extracted_tract_count
                ):

                    raise ValueError(
                        "Census Tract GEOID validation failed."
                    )

                logger.info(
                    "GEOID validation passed. Unique GEOIDs: %s",
                    unique_geoid_count
                )

                arcpy.AddMessage(
                    "[PASS] All Census Tract GEOIDs are valid and unique."
                )


                # S3.03.05 - Project Spatial Data

                arcpy.AddMessage(
                    "Preparing projected Census Tract data..."
                )

                target_sr = arcpy.SpatialReference(26915)

                projected_tracts = os.path.join(
                    working_gdb,
                    "Harris_Census_Tracts_2024_Projected"
                )

                source_sr = arcpy.Describe(
                    harris_tracts
                ).spatialReference

                arcpy.AddMessage(
                    "Source coordinate system: " + source_sr.name
                )

                arcpy.AddMessage(
                    "Target coordinate system: " + target_sr.name
                )

                if source_sr.name == "Unknown":
                    raise ValueError(
                        "Source coordinate system is unknown."
                    )

                if arcpy.Exists(projected_tracts):

                    arcpy.AddMessage(
                        "[EXISTS] Harris_Census_Tracts_2024_Projected"
                    )

                else:

                    project_result = arcpy.management.Project(
                        harris_tracts,
                        projected_tracts,
                        target_sr
                    )

                    arcpy.AddMessage(
                        "[CREATED] Harris_Census_Tracts_2024_Projected"
                    )

                # Verify projected coordinate system

                projected_sr = arcpy.Describe(
                    projected_tracts
                ).spatialReference

                if projected_sr.factoryCode != 26915:

                    raise ValueError(
                        "Projected coordinate system validation failed."
                    )

                # Verify projected feature count

                projected_count = int(
                    arcpy.management.GetCount(
                        projected_tracts
                    )[0]
                )

                arcpy.AddMessage(
                    f"Projected tract count: {projected_count}"
                )

                if projected_count != extracted_tract_count:

                    raise ValueError(
                        "Projected Census Tract count mismatch."
                    )

                arcpy.AddMessage(
                    "Linear unit: " + projected_sr.linearUnitName
                )

                logger.info(
                    "Projected Census Tracts: %s",
                    projected_tracts
                )

                logger.info(
                    "Projected tract count: %s",
                    projected_count
                )

                arcpy.AddMessage(
                    "[PASS] Projected Census Tract data verified."
                )


                # S3.03.06 - Configure Safe Dataset Rerun

                arcpy.AddMessage(
                    "Validating spatial datasets for safe rerun..."
                )

                projected_geoid_values = set()

                with arcpy.da.SearchCursor(
                    projected_tracts,
                    ["GEOID"]
                ) as cursor:

                    for row in cursor:

                        projected_geoid_values.add(row[0])

                missing_projected_geoids = (
                    geoid_values - projected_geoid_values
                )

                unexpected_projected_geoids = (
                    projected_geoid_values - geoid_values
                )

                arcpy.AddMessage(
                    f"Original unique GEOIDs: {len(geoid_values)}"
                )

                arcpy.AddMessage(
                    "Projected unique GEOIDs: "
                    + str(len(projected_geoid_values))
                )

                arcpy.AddMessage(
                    "Missing projected GEOIDs: "
                    + str(len(missing_projected_geoids))
                )

                arcpy.AddMessage(
                    "Unexpected projected GEOIDs: "
                    + str(len(unexpected_projected_geoids))
                )

                if (
                    missing_projected_geoids
                    or unexpected_projected_geoids
                    or len(projected_geoid_values) != projected_count
                ):

                    raise ValueError(
                        "Spatial dataset GEOID consistency "
                        "validation failed."
                    )

                logger.info(
                    "Spatial dataset GEOID consistency verified."
                )

                arcpy.AddMessage(
                    "[PASS] Original and projected GEOIDs match."
                )

                arcpy.AddMessage(
                    "[PASS] Spatial datasets validated for reuse."
                )

                logger.info(
                    "Spatial dataset rerun validation completed."
                )


                # S3.03.07 - Integrated Spatial Processing Summary

                arcpy.AddMessage(
                    "----------------------------------------"
                )

                arcpy.AddMessage(
                    "CENSUS TRACT SPATIAL PROCESSING SUMMARY"
                )

                arcpy.AddMessage(
                    "----------------------------------------"
                )

                spatial_summary = {
                    "Study Area": "Harris County, Texas",
                    "Data Year": "2024",
                    "Extracted Census Tracts": extracted_tract_count,
                    "Unique GEOIDs": unique_geoid_count,
                    "Missing GEOIDs": missing_geoid_count,
                    "Invalid GEOIDs": invalid_geoid_count,
                    "Duplicate GEOIDs": duplicate_geoid_count,
                    "Projected Census Tracts": projected_count,
                    "Coordinate System": projected_sr.name,
                    "WKID": projected_sr.factoryCode,
                    "Linear Unit": projected_sr.linearUnitName,
                    "GEOID Consistency": "PASS"
                }

                for summary_name, summary_value in spatial_summary.items():

                    arcpy.AddMessage(
                        f"{summary_name}: {summary_value}"
                    )

                    logger.info(
                        "%s: %s",
                        summary_name,
                        summary_value
                    )

                arcpy.AddMessage(
                    "----------------------------------------"
                )

                arcpy.AddMessage(
                    "[PASS] Census Tract spatial processing completed."
                )

                logger.info(
                    "S3.03 Census Tract spatial processing completed."
                )



            finally:
                delete_result = arcpy.management.Delete(harris_layer)




            # S3.04.01 - Inspect ACS CSV Structure
            arcpy.AddMessage("Inspecting ACS CSV structure...")
            acs_datasets = {
                "Poverty": poverty_csv,
                "Education": education_csv,
                "Language": language_csv,
                "Rent Burden": rent_burden_csv
            }

            for dataset_name, dataset_path in acs_datasets.items():
                with open(dataset_path, "r", encoding="utf-8-sig", newline="") as csv_file:
                    reader = csv.reader(csv_file, strict=True)
                    header = next(reader, [])
                    metadata = next(reader, [])
                    if not header or len(set(header)) != len(header):
                        raise ValueError(f"{dataset_name}: Missing or duplicate CSV headers.")
                    if "GEO_ID" not in header or "NAME" not in header:
                        raise ValueError(f"{dataset_name}: Missing geography fields.")
                    if (len(metadata) != len(header) or
                            metadata[header.index("GEO_ID")] != "Geography" or
                            metadata[header.index("NAME")] != "Geographic Area Name"):
                        raise ValueError(f"{dataset_name}: Expected ACS metadata row not found.")

                    record_count = 0
                    for row in reader:
                        if not row or not any(cell.strip() for cell in row):
                            continue
                        if len(row) != len(header):
                            raise ValueError(f"{dataset_name}: Invalid column count at CSV line {reader.line_num}.")
                        record_count += 1

                if record_count != extracted_tract_count:
                    raise ValueError(
                        f"{dataset_name}: Expected {extracted_tract_count} records; found {record_count}."
                    )
                inspection_message = (
                    f"[PASS] {dataset_name}: {len(header)} columns; "
                    f"1 metadata row excluded; {record_count} data records."
                )
                arcpy.AddMessage(inspection_message)
                logger.info(inspection_message)

            arcpy.AddMessage("[PASS] ACS CSV structure inspection completed.")
            logger.info("S3.04.01 ACS CSV structure inspection completed.")


            # S3.04.02 - Standardize and Match ACS GEOIDs
            arcpy.AddMessage("Standardizing and matching ACS GEOIDs...")
            acs_records_by_geoid = {}
            prefix = "1400000US"
            for dataset_name, dataset_path in acs_datasets.items():
                records = {}
                missing = invalid = duplicates = 0
                with open(dataset_path, "r", encoding="utf-8-sig", newline="") as csv_file:
                    reader = csv.DictReader(csv_file, strict=True)
                    next(reader)  # Metadata row validated in S3.04.01
                    for row in reader:
                        if not any(str(value or "").strip() for value in row.values()):
                            continue
                        raw_id = (row.get("GEO_ID") or "").strip()
                        if not raw_id:
                            missing += 1
                            continue
                        geoid = raw_id[len(prefix):] if raw_id.startswith(prefix) else ""
                        if (len(geoid) != 11 or not geoid.isascii()
                                or not geoid.isdigit() or not geoid.startswith("48201")):
                            invalid += 1
                            continue
                        if geoid in records:
                            duplicates += 1
                            continue
                        records[geoid] = row
                ids = set(records)
                unmatched_tracts = projected_geoid_values - ids
                unexpected_ids = ids - projected_geoid_values
                summary = (
                    f"{dataset_name}: {len(ids)} unique GEOIDs; "
                    f"{missing} missing; {invalid} invalid; {duplicates} duplicate; "
                    f"{len(ids & projected_geoid_values)} matched; "
                    f"{len(unmatched_tracts)} unmatched tracts; "
                    f"{len(unexpected_ids)} unexpected GEOIDs."
                )
                arcpy.AddMessage(summary)
                logger.info(summary)
                if missing or invalid or duplicates or unmatched_tracts or unexpected_ids:
                    raise ValueError(f"{dataset_name}: GEOID validation failed. "
                                     f"Unmatched examples: {sorted(unmatched_tracts)[:5]}; "
                                     f"Unexpected examples: {sorted(unexpected_ids)[:5]}")
                acs_records_by_geoid[dataset_name] = records
                arcpy.AddMessage(f"[PASS] {dataset_name}: GEOID matching verified.")
                logger.info("[PASS] %s: GEOID matching verified.", dataset_name)
            arcpy.AddMessage("[PASS] ACS GEOID standardization and matching completed.")
            logger.info("S3.04.02 ACS GEOID standardization and matching completed.")

            # S3.04.03 - Poverty Indicator Calculation
            arcpy.AddMessage("Calculating Poverty Rate...")
            poverty_rates = {}
            poverty_status_counts = {"valid": 0, "missing": 0, "zero_denominator": 0, "invalid": 0}

            def calculate_poverty_rate(row):
                total = (row.get("B17001_001E") or "").strip()
                below = (row.get("B17001_002E") or "").strip()
                if total in ("", "-", "**", "***", "N", "(X)") or below in ("", "-", "**", "***", "N", "(X)"):
                    return None, "missing"
                try:
                    denominator, numerator = int(total), int(below)
                except ValueError:
                    return None, "invalid"
                if denominator < 0 or numerator < 0 or numerator > denominator:
                    return None, "invalid"
                if denominator == 0:
                    return None, "zero_denominator"
                return 100.0 * numerator / denominator, "valid"

            for geoid, row in acs_records_by_geoid["Poverty"].items():
                rate, status = calculate_poverty_rate(row)
                poverty_rates[geoid] = rate
                poverty_status_counts[status] += 1
                if status != "valid":
                    logger.warning("Poverty GEOID %s: %s", geoid, status)

            valid_poverty_rates = [rate for rate in poverty_rates.values() if rate is not None]
            poverty_summary = {
                "Total poverty records": len(poverty_rates),
                "Valid Poverty Rates": poverty_status_counts["valid"],
                "Missing population values": poverty_status_counts["missing"],
                "Zero denominators": poverty_status_counts["zero_denominator"],
                "Invalid population values": poverty_status_counts["invalid"],
                "Null Poverty Rates": len(poverty_rates) - len(valid_poverty_rates)
            }
            if valid_poverty_rates:
                poverty_summary["Minimum Poverty Rate (%)"] = f"{min(valid_poverty_rates):.4f}"
                poverty_summary["Maximum Poverty Rate (%)"] = f"{max(valid_poverty_rates):.4f}"
            for name, value in poverty_summary.items():
                arcpy.AddMessage(f"{name}: {value}")
                logger.info("%s: %s", name, value)
            if (set(poverty_rates) != projected_geoid_values or not valid_poverty_rates
                    or any(not 0 <= rate <= 100 for rate in valid_poverty_rates)):
                raise ValueError("Poverty indicator validation failed.")
            if poverty_status_counts["invalid"]:
                arcpy.AddWarning("Invalid poverty population values were flagged and assigned Null.")
            arcpy.AddMessage("[PASS] Poverty indicator calculation completed.")
            logger.info("S3.04.03 Poverty indicator calculation completed.")

            # S3.04.04 - Education Indicator Calculation
            arcpy.AddMessage("Calculating Low Educational Attainment Rate...")
            education_rates = {}
            education_status_counts = {"valid": 0, "missing": 0, "zero_denominator": 0, "invalid": 0}

            def calculate_education_rate(row):
                values = [(row.get(f"B15003_{i:03d}E") or "").strip() for i in range(1, 17)]
                if any(value in ("", "-", "**", "***", "N", "(X)") for value in values):
                    return None, "missing"
                try:
                    counts = [int(value) for value in values]
                except ValueError:
                    return None, "invalid"
                denominator, numerator = counts[0], sum(counts[1:])
                if any(value < 0 for value in counts) or numerator > denominator:
                    return None, "invalid"
                if denominator == 0:
                    return None, "zero_denominator"
                return 100.0 * numerator / denominator, "valid"

            for geoid, row in acs_records_by_geoid["Education"].items():
                rate, status = calculate_education_rate(row)
                education_rates[geoid] = rate
                education_status_counts[status] += 1
                if status != "valid":
                    logger.warning("Education GEOID %s: %s", geoid, status)

            valid_education_rates = [rate for rate in education_rates.values() if rate is not None]
            education_summary = {
                "Total education records": len(education_rates),
                "Valid Education Rates": education_status_counts["valid"],
                "Missing population values": education_status_counts["missing"],
                "Zero denominators": education_status_counts["zero_denominator"],
                "Invalid population values": education_status_counts["invalid"],
                "Null Education Rates": len(education_rates) - len(valid_education_rates)
            }
            if valid_education_rates:
                education_summary["Minimum Education Rate (%)"] = f"{min(valid_education_rates):.4f}"
                education_summary["Maximum Education Rate (%)"] = f"{max(valid_education_rates):.4f}"
            for name, value in education_summary.items():
                arcpy.AddMessage(f"{name}: {value}")
                logger.info("%s: %s", name, value)
            if (set(education_rates) != projected_geoid_values or not valid_education_rates
                    or any(not 0 <= rate <= 100 for rate in valid_education_rates)):
                raise ValueError("Education indicator validation failed.")
            if education_status_counts["invalid"]:
                arcpy.AddWarning("Invalid education population values were flagged and assigned Null.")
            arcpy.AddMessage("[PASS] Education indicator calculation completed.")
            logger.info("S3.04.04 Education indicator calculation completed.")


            # S3.04.05 - Language Indicator Calculation
            arcpy.AddMessage("Calculating Limited English-Speaking Households Rate...")
            language_rates = {}
            language_status_counts = {"valid": 0, "missing": 0, "zero_denominator": 0, "invalid": 0}

            def calculate_language_rate(row):
                values = [(row.get(f"C16002_{i:03d}E") or "").strip() for i in (1, 4, 7, 10, 13)]
                if any(value in ("", "-", "**", "***", "N", "(X)") for value in values):
                    return None, "missing"
                try:
                    counts = [int(value) for value in values]
                except ValueError:
                    return None, "invalid"
                denominator, numerator = counts[0], sum(counts[1:])
                if any(value < 0 for value in counts) or numerator > denominator:
                    return None, "invalid"
                if denominator == 0:
                    return None, "zero_denominator"
                return 100.0 * numerator / denominator, "valid"

            for geoid, row in acs_records_by_geoid["Language"].items():
                rate, status = calculate_language_rate(row)
                language_rates[geoid] = rate
                language_status_counts[status] += 1
                if status != "valid":
                    logger.warning("Language GEOID %s: %s", geoid, status)

            valid_language_rates = [rate for rate in language_rates.values() if rate is not None]
            language_summary = {
                "Total language records": len(language_rates),
                "Valid Language Rates": language_status_counts["valid"],
                "Missing household values": language_status_counts["missing"],
                "Zero denominators": language_status_counts["zero_denominator"],
                "Invalid household values": language_status_counts["invalid"],
                "Null Language Rates": len(language_rates) - len(valid_language_rates)
            }
            if valid_language_rates:
                language_summary["Minimum Language Rate (%)"] = f"{min(valid_language_rates):.4f}"
                language_summary["Maximum Language Rate (%)"] = f"{max(valid_language_rates):.4f}"
            for name, value in language_summary.items():
                arcpy.AddMessage(f"{name}: {value}")
                logger.info("%s: %s", name, value)
            if (set(language_rates) != projected_geoid_values or not valid_language_rates
                    or any(not 0 <= rate <= 100 for rate in valid_language_rates)):
                raise ValueError("Language indicator validation failed.")
            if language_status_counts["invalid"]:
                arcpy.AddWarning("Invalid language household values were flagged and assigned Null.")
            arcpy.AddMessage("[PASS] Language indicator calculation completed.")
            logger.info("S3.04.05 Language indicator calculation completed.")



            # S3.04.06 - Rent Burden Indicator Calculation
            arcpy.AddMessage("Calculating Rent Burden Rate...")
            rent_burden_rates = {}
            rent_burden_status_counts = {"valid": 0, "missing": 0, "zero_denominator": 0, "invalid": 0}

            def calculate_rent_burden_rate(row):
                values = [(row.get(f"B25070_{i:03d}E") or "").strip() for i in (1, 7, 8, 9, 10, 11)]
                if any(value in ("", "-", "**", "***", "N", "(X)") for value in values):
                    return None, "missing"
                try:
                    counts = [int(value) for value in values]
                except ValueError:
                    return None, "invalid"
                denominator, numerator = counts[0] - counts[-1], sum(counts[1:-1])
                if any(value < 0 for value in counts) or denominator < 0 or numerator > denominator:
                    return None, "invalid"
                if denominator == 0:
                    return None, "zero_denominator"
                return 100.0 * numerator / denominator, "valid"

            for geoid, row in acs_records_by_geoid["Rent Burden"].items():
                rate, status = calculate_rent_burden_rate(row)
                rent_burden_rates[geoid] = rate
                rent_burden_status_counts[status] += 1
                if status != "valid":
                    logger.warning("Rent Burden GEOID %s: %s", geoid, status)

            valid_rent_burden_rates = [rate for rate in rent_burden_rates.values() if rate is not None]
            rent_burden_summary = {
                "Total rent burden records": len(rent_burden_rates),
                "Valid Rent Burden Rates": rent_burden_status_counts["valid"],
                "Missing household values": rent_burden_status_counts["missing"],
                "Zero denominators": rent_burden_status_counts["zero_denominator"],
                "Invalid household values": rent_burden_status_counts["invalid"],
                "Null Rent Burden Rates": len(rent_burden_rates) - len(valid_rent_burden_rates)
            }
            if valid_rent_burden_rates:
                rent_burden_summary["Minimum Rent Burden Rate (%)"] = f"{min(valid_rent_burden_rates):.4f}"
                rent_burden_summary["Maximum Rent Burden Rate (%)"] = f"{max(valid_rent_burden_rates):.4f}"
            for name, value in rent_burden_summary.items():
                arcpy.AddMessage(f"{name}: {value}")
                logger.info("%s: %s", name, value)
            if (set(rent_burden_rates) != projected_geoid_values or not valid_rent_burden_rates
                    or any(not 0 <= rate <= 100 for rate in valid_rent_burden_rates)):
                raise ValueError("Rent Burden indicator validation failed.")
            if rent_burden_status_counts["invalid"]:
                arcpy.AddWarning("Invalid rent burden household values were flagged and assigned Null.")
            arcpy.AddMessage("[PASS] Rent Burden indicator calculation completed.")
            logger.info("S3.04.06 Rent Burden indicator calculation completed.")


            # S3.04.07 - Combined Socioeconomic Indicator Validation
            arcpy.AddMessage("Validating combined socioeconomic indicators...")
            indicator_rates = {
                "Poverty": poverty_rates,
                "Education": education_rates,
                "Language": language_rates,
                "Rent Burden": rent_burden_rates
            }
            for name, rates in indicator_rates.items():
                if set(rates) != projected_geoid_values:
                    raise ValueError(f"Combined validation: GEOID mismatch for {name}.")
                if any(rate is not None and not 0 <= rate <= 100 for rate in rates.values()):
                    raise ValueError(f"Combined validation: invalid rate for {name}.")
            combined_indicators = {}
            completeness_counts = {i: 0 for i in range(5)}
            for geoid in sorted(projected_geoid_values):
                values = {name: rates[geoid] for name, rates in indicator_rates.items()}
                combined_indicators[geoid] = values
                missing = [name for name, rate in values.items() if rate is None]
                completeness_counts[4 - len(missing)] += 1
                if missing:
                    logger.warning("Incomplete GEOID %s: %s", geoid, ", ".join(missing))
            if sum(completeness_counts.values()) != len(projected_geoid_values):
                raise ValueError("Combined indicator completeness count mismatch.")
            combined_summary = {
                "Total combined records": len(combined_indicators),
                "Complete indicator records": completeness_counts[4],
                "Incomplete indicator records": sum(completeness_counts[i] for i in range(4)),
                **{f"Tracts with {i} valid indicators": completeness_counts[i] for i in range(5)}
            }
            for name, value in combined_summary.items():
                arcpy.AddMessage(f"{name}: {value}")
                logger.info("%s: %s", name, value)
            arcpy.AddMessage("[PASS] Combined socioeconomic indicator validation completed.")
            logger.info("S3.04.07 Combined socioeconomic indicator validation completed.")


            # S3.05.01 - Socioeconomic Geodatabase Table Creation
            arcpy.AddMessage("Preparing socioeconomic indicator table...")
            socioeconomic_table = os.path.join(working_gdb, "Socioeconomic_Indicators_2024")
            socioeconomic_schema = [
                ("GEOID", "TEXT", "String", 11),
                ("POV_RATE", "DOUBLE", "Double", None),
                ("EDU_RATE", "DOUBLE", "Double", None),
                ("LANG_RATE", "DOUBLE", "Double", None),
                ("RENT_RATE", "DOUBLE", "Double", None),
                ("VALID_COUNT", "SHORT", "SmallInteger", None),
                ("DATA_COMPLETE", "SHORT", "SmallInteger", None)
            ]
            created_table = False
            try:
                if not arcpy.Exists(socioeconomic_table):
                    create_table_result = arcpy.management.CreateTable(working_gdb, "Socioeconomic_Indicators_2024")
                    created_table = True
                    for name, gp_type, field_type, length in socioeconomic_schema:
                        kwargs = {"field_length": length} if length is not None else {}
                        add_field_result = arcpy.management.AddField(socioeconomic_table, name, gp_type, **kwargs)
                    arcpy.AddMessage("[CREATED] Socioeconomic_Indicators_2024")
                else:
                    arcpy.AddMessage("[EXISTS] Socioeconomic_Indicators_2024")
                if arcpy.Describe(socioeconomic_table).dataType != "Table":
                    raise ValueError("Socioeconomic output is not a geodatabase table.")
                existing_fields = {field.name.upper(): field for field in arcpy.ListFields(socioeconomic_table)}
                for name, gp_type, field_type, length in socioeconomic_schema:
                    field = existing_fields.get(name)
                    if (field is None or field.type != field_type
                            or (length is not None and field.length != length)
                            or not field.isNullable):
                        raise ValueError(f"Socioeconomic table schema mismatch: {name}")
                    arcpy.AddMessage(f"[PASS] Field: {name} ({gp_type})")
                table_count = int(arcpy.management.GetCount(socioeconomic_table)[0])
                arcpy.AddMessage(f"Socioeconomic table records: {table_count}")
                if table_count not in (0, len(combined_indicators)):
                    raise ValueError("Unexpected socioeconomic table record count; existing records preserved.")
            except Exception:
                if created_table and arcpy.Exists(socioeconomic_table):
                    delete_result = arcpy.management.Delete(socioeconomic_table)
                raise
            arcpy.AddMessage("[PASS] Socioeconomic table schema verified.")
            arcpy.AddMessage("[PASS] Socioeconomic geodatabase table creation completed.")
            logger.info("S3.05.01 Socioeconomic geodatabase table creation completed: %s", socioeconomic_table)


            # S3.05.02 - Socioeconomic Indicator Data Insertion
            arcpy.AddMessage("Preparing socioeconomic indicator records...")
            insert_fields = [field[0] for field in socioeconomic_schema]
            expected_rows = {}
            for geoid, values in combined_indicators.items():
                rates = tuple(values[name] for name in ("Poverty", "Education", "Language", "Rent Burden"))
                valid_count = sum(rate is not None for rate in rates)
                expected_rows[geoid] = rates + (valid_count, int(valid_count == 4))

            def verify_socioeconomic_rows():
                seen = set()
                with arcpy.da.SearchCursor(socioeconomic_table, insert_fields) as cursor:
                    for row in cursor:
                        geoid = row[0]
                        if geoid in seen or geoid not in expected_rows:
                            raise ValueError(f"Duplicate or unexpected socioeconomic GEOID: {geoid}")
                        seen.add(geoid)
                        for actual, expected in zip(row[1:], expected_rows[geoid]):
                            if actual != expected:
                                raise ValueError(f"Socioeconomic value mismatch: {geoid}")
                if seen != set(expected_rows):
                    raise ValueError("Socioeconomic table GEOID coverage mismatch.")
                return len(seen)

            if table_count == 0:
                # An edit operation makes insertion atomic in the file geodatabase.
                with arcpy.da.Editor(working_gdb, multiuser_mode=False):
                    with arcpy.da.InsertCursor(socioeconomic_table, insert_fields, explicit=True) as cursor:
                        for geoid, values in sorted(expected_rows.items()):
                            cursor.insertRow((geoid,) + values)
                    verified_count = verify_socioeconomic_rows()
                arcpy.AddMessage(f"[INSERTED] {verified_count} socioeconomic records.")
            else:
                verified_count = verify_socioeconomic_rows()
                arcpy.AddMessage(f"[REUSED] {verified_count} existing socioeconomic records.")
            arcpy.AddMessage(f"Socioeconomic table records: {verified_count}")
            arcpy.AddMessage(f"Complete records: {completeness_counts[4]}")
            arcpy.AddMessage(f"Incomplete records: {verified_count - completeness_counts[4]}")
            arcpy.AddMessage("[PASS] Socioeconomic table GEOIDs and values verified.")
            arcpy.AddMessage("[PASS] Socioeconomic indicator data insertion completed.")
            logger.info("S3.05.02 Socioeconomic indicator data insertion completed: %s records", verified_count)


            # S3.05.03 - Socioeconomic Table Quality Assurance
            arcpy.AddMessage("Performing socioeconomic table quality assurance...")
            qa_seen = set()
            qa_nulls = [0] * 4
            qa_counts = {i: 0 for i in range(5)}
            with arcpy.da.SearchCursor(socioeconomic_table, insert_fields) as cursor:
                for geoid, pov, edu, lang, rent, valid, complete in cursor:
                    if (not isinstance(geoid, str) or len(geoid) != 11
                            or not geoid.isascii() or not geoid.isdigit()
                            or not geoid.startswith("48201") or geoid in qa_seen):
                        raise ValueError(f"Invalid or duplicate table GEOID: {geoid}")
                    qa_seen.add(geoid)
                    rates = (pov, edu, lang, rent)
                    for i, rate in enumerate(rates):
                        if rate is None:
                            qa_nulls[i] += 1
                        elif not 0 <= rate <= 100:
                            raise ValueError(f"Invalid indicator range: {geoid}, {insert_fields[i+1]}")
                    n = sum(rate is not None for rate in rates)
                    if valid != n or complete != int(n == 4):
                        raise ValueError(f"Inconsistent completeness flags: {geoid}")
                    qa_counts[n] += 1
            if qa_seen != projected_geoid_values:
                raise ValueError("Socioeconomic QA: spatial GEOID coverage mismatch.")
            expected_nulls = [sum(v is None for v in rates.values()) for rates in indicator_rates.values()]
            if qa_nulls != expected_nulls or qa_counts != completeness_counts:
                raise ValueError("Socioeconomic QA: Null or completeness totals mismatch.")
            qa_summary = {
                "Unique table GEOIDs": len(qa_seen),
                "Missing spatial GEOIDs": 0,
                "Unexpected table GEOIDs": 0,
                "Duplicate GEOIDs": 0,
                "Invalid indicator values": 0,
                **{f"{name} Null values": count for name, count in zip(insert_fields[1:5], qa_nulls)},
                "Total Null indicator values": sum(qa_nulls),
                "Complete records": qa_counts[4],
                "Incomplete records": len(qa_seen) - qa_counts[4],
                "Inconsistent completeness flags": 0
            }
            for name, value in qa_summary.items():
                arcpy.AddMessage(f"{name}: {value}")
                logger.info("%s: %s", name, value)
            arcpy.AddMessage("[PASS] Socioeconomic table quality assurance completed.")
            logger.info("S3.05.03 Socioeconomic table quality assurance completed.")


            # S3.05.04 - GEOID-based Attribute Join
            arcpy.AddMessage("Joining socioeconomic indicators to Census Tracts...")
            joined_tracts = os.path.join(working_gdb, "Harris_Socioeconomic_2024")
            join_fields = insert_fields[1:]

            def verify_joined_tracts(dataset):
                fields = {f.name.upper(): f for f in arcpy.ListFields(dataset)}
                for name in join_fields:
                    if name.upper() not in fields:
                        raise ValueError(f"Missing joined field: {name}")
                seen = set()
                with arcpy.da.SearchCursor(dataset, insert_fields) as cursor:
                    for row in cursor:
                        geoid = row[0]
                        if geoid in seen or geoid not in expected_rows:
                            raise ValueError(f"Duplicate or unexpected joined GEOID: {geoid}")
                        seen.add(geoid)
                        if tuple(row[1:]) != expected_rows[geoid]:
                            raise ValueError(f"Joined indicator mismatch: {geoid}")
                if seen != projected_geoid_values:
                    raise ValueError("Joined feature class GEOID coverage mismatch.")
                desc = arcpy.Describe(dataset)
                if desc.shapeType != "Polygon" or desc.spatialReference.factoryCode != 26915:
                    raise ValueError("Joined feature class spatial properties mismatch.")
                return len(seen)

            if arcpy.Exists(joined_tracts):
                joined_count = verify_joined_tracts(joined_tracts)
                arcpy.AddMessage("[REUSED] Harris_Socioeconomic_2024")
            else:
                source_fields = {f.name.upper() for f in arcpy.ListFields(projected_tracts)}
                if source_fields.intersection(name.upper() for name in join_fields):
                    raise ValueError("Projected feature class already contains indicator fields.")
                try:
                    copy_features_result = arcpy.management.CopyFeatures(projected_tracts, joined_tracts)
                    join_field_result = arcpy.management.JoinField(joined_tracts, "GEOID", socioeconomic_table,
                                               "GEOID", join_fields)
                    joined_count = verify_joined_tracts(joined_tracts)
                except Exception:
                    if arcpy.Exists(joined_tracts):
                        delete_result = arcpy.management.Delete(joined_tracts)
                    raise
                arcpy.AddMessage("[CREATED] Harris_Socioeconomic_2024")
            for name, value in (("Joined Census Tracts", joined_count),
                                ("Matched GEOIDs", joined_count),
                                ("Unmatched GEOIDs", 0),
                                ("Transferred indicator and flag fields", len(join_fields)),
                                ("Complete records", qa_counts[4]),
                                ("Incomplete records", joined_count - qa_counts[4])):
                arcpy.AddMessage(f"{name}: {value}")
                logger.info("%s: %s", name, value)
            arcpy.AddMessage("[PASS] GEOID-based attribute join completed.")
            logger.info("S3.05.04 GEOID-based attribute join completed: %s", joined_tracts)


            # S3.05.05 - Post-Join Quality Assurance
            arcpy.AddMessage("Performing post-join quality assurance...")
            source_geometry = {}
            with arcpy.da.SearchCursor(projected_tracts, ["GEOID", "SHAPE@"]) as cursor:
                for geoid, geometry in cursor:
                    if geoid in source_geometry or geometry is None or geometry.pointCount == 0:
                        raise ValueError(f"Invalid source geometry or duplicate GEOID: {geoid}")
                    source_geometry[geoid] = geometry
            table_values = {}
            with arcpy.da.SearchCursor(socioeconomic_table, insert_fields) as cursor:
                for row in cursor:
                    if row[0] in table_values:
                        raise ValueError(f"Duplicate source table GEOID: {row[0]}")
                    table_values[row[0]] = tuple(row[1:])
            joined_seen = set()
            joined_nulls = [0] * 4
            joined_complete = 0
            with arcpy.da.SearchCursor(joined_tracts, list(insert_fields) + ["SHAPE@"]) as cursor:
                for row in cursor:
                    geoid, geometry = row[0], row[-1]
                    if geoid in joined_seen or geoid not in source_geometry or geoid not in table_values:
                        raise ValueError(f"Duplicate or unmatched post-join GEOID: {geoid}")
                    joined_seen.add(geoid)
                    if geometry is None or geometry.pointCount == 0 or not geometry.equals(source_geometry[geoid]):
                        raise ValueError(f"Post-join geometry mismatch: {geoid}")
                    if tuple(row[1:-1]) != table_values[geoid]:
                        raise ValueError(f"Post-join attribute mismatch: {geoid}")
                    for i, value in enumerate(row[1:5]):
                        joined_nulls[i] += int(value is None)
                    joined_complete += int(row[6] == 1)
            if joined_seen != set(source_geometry) or joined_seen != set(table_values):
                raise ValueError("Post-join GEOID coverage mismatch.")
            if joined_nulls != qa_nulls or joined_complete != qa_counts[4]:
                raise ValueError("Post-join completeness totals mismatch.")
            post_join_summary = {
                "Verified joined GEOIDs": len(joined_seen),
                "Geometry mismatches": 0,
                "Attribute mismatches": 0,
                "Missing or unexpected GEOIDs": 0,
                "Duplicate GEOIDs": 0,
                "Total Null indicator values": sum(joined_nulls),
                "Complete records": joined_complete,
                "Incomplete records": len(joined_seen) - joined_complete
            }
            for name, value in post_join_summary.items():
                arcpy.AddMessage(f"{name}: {value}")
                logger.info("%s: %s", name, value)
            arcpy.AddMessage("[PASS] Post-join quality assurance completed.")
            logger.info("S3.05.05 Post-join quality assurance completed.")


            # S3.06.01 - Complete-case Reference Population Preparation
            arcpy.AddMessage("Preparing complete-case reference population...")
            reference_population = {}
            incomplete_geoids = set()
            reference_seen = set()
            with arcpy.da.SearchCursor(joined_tracts, insert_fields) as cursor:
                for row in cursor:
                    geoid = row[0]
                    rates = tuple(row[1:5])
                    valid_count = sum(value is not None for value in rates)
                    if geoid in reference_seen or geoid not in joined_seen:
                        raise ValueError(f"Duplicate or unexpected reference GEOID: {geoid}")
                    reference_seen.add(geoid)
                    if any(value is not None and not (0 <= value <= 100) for value in rates):
                        raise ValueError(f"Invalid reference indicator: {geoid}")
                    if row[5] != valid_count or row[6] != int(valid_count == 4):
                        raise ValueError(f"Inconsistent reference completeness flags: {geoid}")
                    if valid_count == 4:
                        reference_population[geoid] = rates
                    else:
                        incomplete_geoids.add(geoid)
            if reference_seen != joined_seen or len(reference_population) != joined_complete:
                raise ValueError("Reference population coverage or completeness mismatch.")
            if set(reference_population) & incomplete_geoids or len(reference_population) < 2:
                raise ValueError("Invalid reference population partition or insufficient complete cases.")
            reference_summary = {
                "Total Census Tracts": len(reference_seen),
                "Eligible complete-case tracts": len(reference_population),
                "Excluded incomplete tracts": len(incomplete_geoids),
                "Eligible indicator values": len(reference_population) * 4,
                "Null values in reference population": 0,
                "Reference population coverage (%)": f"{100 * len(reference_population) / len(reference_seen):.4f}"
            }
            for name, value in reference_summary.items():
                arcpy.AddMessage(f"{name}: {value}")
                logger.info("%s: %s", name, value)
            arcpy.AddMessage("[PASS] Complete-case reference population preparation completed.")
            logger.info("S3.06.01 Complete-case reference population preparation completed.")


            # S3.06.02 - Percentile Rank Normalization
            arcpy.AddMessage("Calculating percentile rank normalization...")
            def percentile_ranks(values):
                ordered = sorted(values.items(), key=lambda item: item[1])
                n = len(ordered)
                if n < 2:
                    raise ValueError("At least two observations are required.")
                result = {}
                start = 0
                while start < n:
                    end = start + 1
                    while end < n and ordered[end][1] == ordered[start][1]:
                        end += 1
                    # Average zero-based rank for tied observations.
                    score = 100.0 * (start + end - 1) / (2 * (n - 1))
                    for geoid, _ in ordered[start:end]:
                        result[geoid] = score
                    start = end
                return result

            percentile_scores = {geoid: [None] * 4 for geoid in reference_seen}
            for i, field in enumerate(("POV_RATE", "EDU_RATE", "LANG_RATE", "RENT_RATE")):
                values = {geoid: rates[i] for geoid, rates in reference_population.items()}
                ranks = percentile_ranks(values)
                if set(ranks) != set(reference_population):
                    raise ValueError(f"Percentile GEOID coverage mismatch: {field}")
                if any(not 0 <= score <= 100 for score in ranks.values()):
                    raise ValueError(f"Percentile range violation: {field}")
                ordered = sorted(values, key=values.get)
                for a, b in zip(ordered, ordered[1:]):
                    if ranks[a] > ranks[b] or (values[a] == values[b] and ranks[a] != ranks[b]):
                        raise ValueError(f"Percentile ordering or tie violation: {field}")
                if abs(sum(ranks.values()) / len(ranks) - 50.0) > 1e-9:
                    raise ValueError(f"Unexpected mean percentile: {field}")
                for geoid, score in ranks.items():
                    percentile_scores[geoid][i] = score
                message = (f"[PASS] {field}: {len(ranks)} valid percentiles; "
                           f"minimum={min(ranks.values()):.4f}; maximum={max(ranks.values()):.4f}; "
                           f"mean={sum(ranks.values()) / len(ranks):.4f}")
                arcpy.AddMessage(message)
                logger.info(message)
            if any(any(v is not None for v in percentile_scores[g]) for g in incomplete_geoids):
                raise ValueError("Incomplete tract received percentile scores.")
            if any(any(v is None for v in percentile_scores[g]) for g in reference_population):
                raise ValueError("Complete tract missing percentile scores.")
            for name, value in (("Normalized complete-case tracts", len(reference_population)),
                                ("Excluded incomplete tracts", len(incomplete_geoids)),
                                ("Valid percentile scores", len(reference_population) * 4),
                                ("Null percentile scores", len(incomplete_geoids) * 4)):
                arcpy.AddMessage(f"{name}: {value}")
                logger.info("%s: %s", name, value)
            arcpy.AddMessage("[PASS] Percentile rank normalization completed.")
            logger.info("S3.06.02 Percentile rank normalization completed.")


            # S3.06.03 - Equal-weight SVI Calculation
            arcpy.AddMessage("Calculating equal-weight socioeconomic vulnerability index...")
            svi_scores = {}
            for geoid, scores in percentile_scores.items():
                if len(scores) != 4:
                    raise ValueError(f"Unexpected percentile count: {geoid}")
                if geoid in incomplete_geoids:
                    if any(v is not None for v in scores):
                        raise ValueError(f"Unexpected incomplete-case percentile: {geoid}")
                    svi_scores[geoid] = None
                elif geoid in reference_population:
                    if any(v is None or not 0 <= v <= 100 for v in scores):
                        raise ValueError(f"Invalid complete-case percentile: {geoid}")
                    svi_scores[geoid] = sum(scores) / 4.0
                else:
                    raise ValueError(f"Unexpected SVI GEOID: {geoid}")
            valid_svi = {g: v for g, v in svi_scores.items() if v is not None}
            if set(svi_scores) != reference_seen or set(valid_svi) != set(reference_population):
                raise ValueError("SVI GEOID coverage mismatch.")
            if {g for g, v in svi_scores.items() if v is None} != incomplete_geoids:
                raise ValueError("SVI incomplete-case coverage mismatch.")
            if any(not 0 <= v <= 100 for v in valid_svi.values()):
                raise ValueError("SVI range violation.")
            mean_svi = sum(valid_svi.values()) / len(valid_svi)
            if abs(mean_svi - 50.0) > 1e-9:
                raise ValueError("Unexpected mean SVI.")
            svi_summary = {
                "Total SVI records": len(svi_scores),
                "Valid SVI scores": len(valid_svi),
                "Null SVI scores": len(incomplete_geoids),
                "Indicator weight (%)": 25,
                "Minimum SVI": f"{min(valid_svi.values()):.4f}",
                "Maximum SVI": f"{max(valid_svi.values()):.4f}",
                "Mean SVI": f"{mean_svi:.4f}"
            }
            for name, value in svi_summary.items():
                arcpy.AddMessage(f"{name}: {value}")
                logger.info("%s: %s", name, value)
            arcpy.AddMessage("[PASS] Equal-weight SVI calculation completed.")
            logger.info("S3.06.03 Equal-weight SVI calculation completed.")


            # S3.06.04 - Vulnerability Classification
            arcpy.AddMessage("Classifying socioeconomic vulnerability...")

            def linear_quantile(values, q):
                ordered = sorted(values)
                if not ordered or not 0 <= q <= 1:
                    raise ValueError("Invalid quantile input.")
                position = (len(ordered) - 1) * q
                lower = int(position)
                upper = min(lower + 1, len(ordered) - 1)
                return ordered[lower] + (position - lower) * (ordered[upper] - ordered[lower])

            svi_thresholds = [linear_quantile(valid_svi.values(), q)
                              for q in (0.2, 0.4, 0.6, 0.8)]
            svi_classes = {g: None if v is None else
                           1 + sum(v > t for t in svi_thresholds)
                           for g, v in svi_scores.items()}
            class_counts = {c: 0 for c in range(1, 6)}
            for g, c in svi_classes.items():
                if c is not None:
                    class_counts[c] += 1
            if set(svi_classes) != reference_seen or sum(class_counts.values()) != len(valid_svi):
                raise ValueError("SVI classification coverage mismatch.")
            if {g for g, c in svi_classes.items() if c is None} != incomplete_geoids:
                raise ValueError("SVI classification null coverage mismatch.")
            ordered_geoids = sorted(valid_svi, key=valid_svi.get)
            for a, b in zip(ordered_geoids, ordered_geoids[1:]):
                if svi_classes[a] > svi_classes[b] or (valid_svi[a] == valid_svi[b] and svi_classes[a] != svi_classes[b]):
                    raise ValueError("SVI classification ordering or tie violation.")
            if len(set(svi_thresholds)) != 4:
                arcpy.AddWarning("Duplicate SVI quantile thresholds; ties retained.")
                logger.warning("Duplicate SVI quantile thresholds; ties retained.")
            if any(n == 0 for n in class_counts.values()):
                arcpy.AddWarning("One or more SVI classes are empty; no artificial separation applied.")
                logger.warning("One or more SVI classes are empty.")
            arcpy.AddMessage("Quantile method: linear interpolation (n-1).")
            logger.info("Quantile method: linear interpolation (n-1).")
            for q, threshold in zip((20, 40, 60, 80), svi_thresholds):
                message = f"Q{q}: {threshold:.8f}"
                arcpy.AddMessage(message)
                logger.info(message)
            for c, label in enumerate(("Very Low", "Low", "Moderate", "High", "Very High"), 1):
                message = f"Class {c} ({label}): {class_counts[c]}"
                arcpy.AddMessage(message)
                logger.info(message)
            arcpy.AddMessage(f"Classified tracts: {sum(class_counts.values())}")
            arcpy.AddMessage(f"Null SVI classes: {len(incomplete_geoids)}")
            logger.info("Classified tracts: %s; Null SVI classes: %s", sum(class_counts.values()), len(incomplete_geoids))
            arcpy.AddMessage("[PASS] SVI vulnerability classification completed.")
            logger.info("S3.06.04 SVI vulnerability classification completed.")


            # S3.06.05 - Min-Max Sensitivity Analysis
            arcpy.AddMessage("Calculating Min-Max sensitivity analysis...")
            minmax_scores = {g: [None] * 4 for g in reference_seen}
            for i, field in enumerate(("POV_RATE", "EDU_RATE", "LANG_RATE", "RENT_RATE")):
                values = {g: rates[i] for g, rates in reference_population.items()}
                lo, hi = min(values.values()), max(values.values())
                if hi == lo:
                    arcpy.AddWarning(f"Constant indicator {field}; assigning neutral score 50.")
                    logger.warning("Constant indicator %s; assigning neutral score 50.", field)
                for g, v in values.items():
                    minmax_scores[g][i] = 50.0 if hi == lo else 100.0 * ((v - lo) / (hi - lo))
                message = f"{field}: raw minimum={lo:.4f}; raw maximum={hi:.4f}"
                arcpy.AddMessage(message)
                logger.info(message)
            minmax_svi = {g: None if g in incomplete_geoids else sum(scores) / 4.0
                          for g, scores in minmax_scores.items()}
            valid_minmax = {g: v for g, v in minmax_svi.items() if v is not None}
            if set(valid_minmax) != set(valid_svi) or set(minmax_svi) != reference_seen:
                raise ValueError("Min-Max GEOID coverage mismatch.")
            if any(not 0 <= v <= 100 for g in valid_minmax for v in minmax_scores[g]):
                raise ValueError("Min-Max indicator range violation.")
            if any(not 0 <= v <= 100 for v in valid_minmax.values()):
                raise ValueError("Min-Max SVI range violation.")
            if any(any(v is not None for v in minmax_scores[g]) for g in incomplete_geoids):
                raise ValueError("Incomplete tract received Min-Max scores.")
            minmax_thresholds = [linear_quantile(valid_minmax.values(), q) for q in (0.2, 0.4, 0.6, 0.8)]
            minmax_classes = {g: None if v is None else 1 + sum(v > t for t in minmax_thresholds)
                              for g, v in minmax_svi.items()}
            if len(set(minmax_thresholds)) != 4:
                arcpy.AddWarning("Duplicate Min-Max quantile thresholds; ties retained.")
                logger.warning("Duplicate Min-Max quantile thresholds; ties retained.")
            svi_differences = {g: None if v is None else minmax_svi[g] - v for g, v in svi_scores.items()}
            class_differences = {g: None if c is None else minmax_classes[g] - c for g, c in svi_classes.items()}
            # Spearman correlation: Pearson correlation of average ranks, with ties.
            a = percentile_ranks(valid_svi)
            b = percentile_ranks(valid_minmax)
            ma, mb = sum(a.values()) / len(a), sum(b.values()) / len(b)
            den = (sum((v-ma)**2 for v in a.values()) * sum((v-mb)**2 for v in b.values())) ** 0.5
            spearman_rho = None if den == 0 else max(-1.0, min(1.0, sum((a[g]-ma)*(b[g]-mb) for g in a) / den))
            if spearman_rho is None:
                arcpy.AddWarning("Spearman correlation undefined for constant composite ranks.")
                logger.warning("Spearman correlation undefined for constant composite ranks.")
            n = len(valid_svi)
            unchanged = sum(class_differences[g] == 0 for g in valid_svi)
            primary_top = {g for g in valid_svi if svi_classes[g] == 5}
            alternative_top = {g for g in valid_svi if minmax_classes[g] == 5}
            shared_top = len(primary_top & alternative_top)
            sensitivity_summary = {
                "Valid Min-Max SVI scores": n,
                "Null Min-Max SVI scores": len(incomplete_geoids),
                "Minimum Min-Max SVI": f"{min(valid_minmax.values()):.4f}",
                "Maximum Min-Max SVI": f"{max(valid_minmax.values()):.4f}",
                "Mean Min-Max SVI": f"{sum(valid_minmax.values()) / n:.4f}",
                "Mean absolute SVI difference": f"{sum(abs(svi_differences[g]) for g in valid_svi) / n:.4f}",
                "Spearman rank correlation": "Undefined" if spearman_rho is None else f"{spearman_rho:.6f}",
                "Unchanged vulnerability classes": unchanged,
                "Changed vulnerability classes": n - unchanged,
                "Class agreement (%)": f"{100 * unchanged / n:.4f}",
                "Primary Very High tracts": len(primary_top),
                "Min-Max Very High tracts": len(alternative_top),
                "Shared Very High tracts": shared_top,
                "Primary Very High retained (%)": f"{100 * shared_top / len(primary_top):.4f}" if primary_top else "Undefined"
            }
            for name, value in sensitivity_summary.items():
                arcpy.AddMessage(f"{name}: {value}")
                logger.info("%s: %s", name, value)
            arcpy.AddMessage("[PASS] Min-Max sensitivity analysis completed.")
            logger.info("S3.06.05 Min-Max sensitivity analysis completed.")


            # S3.06.06 - SVI Spatial Output Creation
            arcpy.AddMessage("Creating permanent SVI spatial output...")
            svi_output = os.path.join(working_gdb, "Harris_SVI_2024")
            svi_schema = [(f, "DOUBLE") for f in ("POV_PCT", "EDU_PCT", "LANG_PCT", "RENT_PCT", "SVI", "POV_MM", "EDU_MM", "LANG_MM", "RENT_MM", "SVI_MM", "SVI_DIFF")] + [(f, "SHORT") for f in ("SVI_CLASS", "MM_CLASS", "CLASS_DIFF")]
            svi_fields = [f for f, t in svi_schema]
            svi_expected = {g: tuple(percentile_scores[g]) + (svi_scores[g],) + tuple(minmax_scores[g]) + (minmax_svi[g], svi_differences[g], svi_classes[g], minmax_classes[g], class_differences[g]) for g in reference_seen}

            def verify_svi_output(dataset):
                verify_joined_tracts(dataset)
                schema = {f.name.upper(): f for f in arcpy.ListFields(dataset)}
                for name, kind in svi_schema:
                    if name not in schema or schema[name].type != {"DOUBLE": "Double", "SHORT": "SmallInteger"}[kind] or not schema[name].isNullable:
                        raise ValueError(f"Invalid SVI output field: {name}")
                seen = set()
                with arcpy.da.SearchCursor(dataset, ["GEOID"] + svi_fields + ["SHAPE@"]) as cursor:
                    for row in cursor:
                        g = row[0]
                        if g in seen or g not in svi_expected:
                            raise ValueError(f"Duplicate or unexpected SVI GEOID: {g}")
                        seen.add(g)
                        if row[-1] is None or not row[-1].equals(source_geometry[g]):
                            raise ValueError(f"SVI output geometry mismatch: {g}")
                        if tuple(row[1:-1]) != svi_expected[g]:
                            raise ValueError(f"SVI output value mismatch: {g}")
                if seen != reference_seen:
                    raise ValueError("SVI output GEOID coverage mismatch.")
                return len(seen)

            if arcpy.Exists(svi_output):
                output_count = verify_svi_output(svi_output)
                arcpy.AddMessage("[REUSED] Harris_SVI_2024")
            else:
                try:
                    copy_features_result = arcpy.management.CopyFeatures(joined_tracts, svi_output)
                    for name, kind in svi_schema:
                        add_field_result = arcpy.management.AddField(svi_output, name, kind, field_is_nullable="NULLABLE")
                    with arcpy.da.UpdateCursor(svi_output, ["GEOID"] + svi_fields, explicit=True) as cursor:
                        for row in cursor:
                            cursor.updateRow([row[0]] + list(svi_expected[row[0]]))
                    output_count = verify_svi_output(svi_output)
                except Exception:
                    if arcpy.Exists(svi_output):
                        delete_result = arcpy.management.Delete(svi_output)
                    raise
                arcpy.AddMessage("[CREATED] Harris_SVI_2024")
            for name, value in (("SVI spatial output", svi_output), ("Output Census Tracts", output_count), ("New SVI fields", len(svi_fields)), ("Valid SVI scores", len(valid_svi)), ("Null SVI scores", len(incomplete_geoids))):
                arcpy.AddMessage(f"{name}: {value}")
                logger.info("%s: %s", name, value)
            arcpy.AddMessage("[PASS] SVI spatial output creation completed.")
            logger.info("S3.06.06 SVI spatial output creation completed.")


            # S3.06.07 - Final SVI Quality Assurance
            arcpy.AddMessage("Performing final SVI quality assurance...")
            verify_svi_output(svi_output)
            from math import isfinite, isclose
            qa_seen = set()
            qa_valid = qa_null = qa_changed = qa_shared = 0
            qa_classes = dict.fromkeys(range(1, 6), 0)
            qa_mm_classes = dict.fromkeys(range(1, 6), 0)
            qa_sum = 0.0
            qa_abs_diff = 0.0
            with arcpy.da.SearchCursor(svi_output, ["GEOID", "DATA_COMPLETE"] + svi_fields) as cursor:
                for row in cursor:
                    g, complete = row[:2]
                    d = dict(zip(svi_fields, row[2:]))
                    if g in qa_seen or g not in reference_seen:
                        raise ValueError(f"Final QA GEOID mismatch: {g}")
                    qa_seen.add(g)
                    if complete != int(g in reference_population):
                        raise ValueError(f"Final QA completeness mismatch: {g}")
                    if not complete:
                        if any(v is not None for v in d.values()):
                            raise ValueError(f"Incomplete tract has SVI values: {g}")
                        qa_null += 1
                        continue
                    for f in svi_fields:
                        if d[f] is None or not isfinite(d[f]):
                            raise ValueError(f"Missing or nonfinite SVI value: {g}, {f}")
                    for f in svi_fields:
                        if f not in ("SVI_DIFF", "CLASS_DIFF", "SVI_CLASS", "MM_CLASS") and not 0 <= d[f] <= 100:
                            raise ValueError(f"SVI range violation: {g}, {f}")
                    for score, components, cls, thresholds in (
                        ("SVI", ("POV_PCT", "EDU_PCT", "LANG_PCT", "RENT_PCT"), "SVI_CLASS", svi_thresholds),
                        ("SVI_MM", ("POV_MM", "EDU_MM", "LANG_MM", "RENT_MM"), "MM_CLASS", minmax_thresholds)):
                        if not isclose(d[score], sum(d[f] for f in components)/4, rel_tol=0, abs_tol=1e-9):
                            raise ValueError(f"Composite formula mismatch: {g}, {score}")
                        if d[cls] != 1 + sum(d[score] > t for t in thresholds):
                            raise ValueError(f"Classification mismatch: {g}, {cls}")
                    if not isclose(d["SVI_DIFF"], d["SVI_MM"]-d["SVI"], rel_tol=0, abs_tol=1e-9) or d["CLASS_DIFF"] != d["MM_CLASS"]-d["SVI_CLASS"]:
                        raise ValueError(f"Sensitivity difference mismatch: {g}")
                    qa_valid += 1
                    qa_sum += d["SVI"]
                    qa_abs_diff += abs(d["SVI_DIFF"])
                    qa_classes[d["SVI_CLASS"]] += 1
                    qa_mm_classes[d["MM_CLASS"]] += 1
                    qa_changed += int(d["CLASS_DIFF"] != 0)
                    qa_shared += int(d["SVI_CLASS"] == d["MM_CLASS"] == 5)
            if qa_seen != reference_seen or qa_valid != len(valid_svi) or qa_null != len(incomplete_geoids) or qa_classes != class_counts or qa_changed != n-unchanged or qa_shared != shared_top or qa_mm_classes != {c: sum(v == c for v in minmax_classes.values()) for c in range(1,6)}:
                raise ValueError("Final SVI aggregate reconciliation failed.")
            for name, value in (("Verified Census Tracts", len(qa_seen)), ("Valid SVI records", qa_valid), ("Excluded incomplete records", qa_null), ("Null derived SVI values", qa_null*len(svi_fields)), ("Mean primary SVI", f"{qa_sum/qa_valid:.4f}"), ("Mean absolute SVI difference", f"{qa_abs_diff/qa_valid:.4f}"), ("Primary class counts", qa_classes), ("Alternative class counts", qa_mm_classes), ("Changed vulnerability classes", qa_changed), ("Shared Very High tracts", qa_shared), ("Formula, classification and sensitivity mismatches", 0)):
                arcpy.AddMessage(f"{name}: {value}")
                logger.info("%s: %s", name, value)
            arcpy.AddMessage("[PASS] Final SVI quality assurance completed.")
            logger.info("S3.06.07 Final SVI quality assurance completed.")


            # S3.07 - TRI Facility Preparation
            # S3.07.01 - TRI CSV Structure Inspection
            arcpy.AddMessage("Inspecting TRI CSV structure...")
            logger.info("S3.07.01 TRI CSV structure inspection started.")
            tri_field_map = {
                "1. YEAR": "REPORT_YEAR",
                "2. TRIFD": "TRI_ID",
                "3. FRS ID": "FRS_ID",
                "4. FACILITY NAME": "FAC_NAME",
                "5. STREET ADDRESS": "ADDRESS",
                "6. CITY": "CITY",
                "7. COUNTY": "COUNTY",
                "8. ST": "STATE",
                "12. LATITUDE": "LATITUDE",
                "13. LONGITUDE": "LONGITUDE",
                "14. HORIZONTAL DATUM": "SRC_DATUM"
            }
            tri_record_count = 0
            tri_unique_ids = set()
            tri_harris_ids = set()
            tri_harris_records = 0
            tri_year_counts = {}
            tri_state_counts = {}
            tri_datum_counts = {}
            tri_missing = dict.fromkeys(tri_field_map.values(), 0)
            with open(tri_csv, "r", encoding="utf-8-sig", newline="") as csv_file:
                reader = csv.DictReader(csv_file, strict=True)
                tri_header = reader.fieldnames or []
                if not tri_header or any(not f.strip() for f in tri_header) or len(set(tri_header)) != len(tri_header):
                    raise ValueError("TRI CSV has missing or duplicate column headers.")
                missing_fields = [f for f in tri_field_map if f not in tri_header]
                if missing_fields:
                    raise ValueError("TRI CSV missing required fields: " + ", ".join(missing_fields))
                for row in reader:
                    if None in row or any(v is None for v in row.values()):
                        raise ValueError(f"TRI CSV invalid column count at line {reader.line_num}.")
                    tri_record_count += 1
                    values = {target: row[source].strip() for source, target in tri_field_map.items()}
                    for field, value in values.items():
                        if not value:
                            tri_missing[field] += 1
                    facility_id = values["TRI_ID"]
                    year = values["REPORT_YEAR"]
                    state = values["STATE"].upper()
                    datum = values["SRC_DATUM"].upper() or "(blank)"
                    for counts, value in ((tri_year_counts, year), (tri_state_counts, state), (tri_datum_counts, datum)):
                        counts[value] = counts.get(value, 0) + 1
                    if facility_id:
                        tri_unique_ids.add(facility_id)
                    if values["COUNTY"].upper() == "HARRIS":
                        tri_harris_records += 1
                        if facility_id:
                            tri_harris_ids.add(facility_id)

            for name, value in (
                ("TRI CSV columns", len(tri_header)),
                ("TRI reporting records", tri_record_count),
                ("Unique Texas facility IDs", len(tri_unique_ids)),
                ("Reported Harris County records", tri_harris_records),
                ("Reported Harris County unique IDs", len(tri_harris_ids)),
                ("Reporting year counts", tri_year_counts),
                ("State counts", tri_state_counts),
                ("Horizontal datum counts", tri_datum_counts),
                ("Blank required-field values", tri_missing)
            ):
                arcpy.AddMessage(f"{name}: {value}")
                logger.info("%s: %s", name, value)
            if not tri_record_count or not tri_unique_ids:
                raise ValueError("TRI CSV contains no usable facility identifiers.")
            if tri_year_counts != {"2024": tri_record_count} or tri_state_counts != {"TX": tri_record_count}:
                raise ValueError("TRI CSV contains unexpected reporting years or states.")
            if (len(tri_header), tri_record_count, len(tri_unique_ids), len(tri_harris_ids)) != (122, 9536, 1950, 361):
                raise ValueError("TRI CSV counts differ from the verified project input baseline; investigate before continuing.")
            if tri_missing["TRI_ID"] or tri_missing["LATITUDE"] or tri_missing["LONGITUDE"]:
                warning = "TRI CSV contains blank identifiers or coordinates; resolve during facility validation."
                arcpy.AddWarning(warning)
                logger.warning(warning)
            if tri_missing["SRC_DATUM"]:
                warning = "TRI horizontal datum is missing for some or all records; WGS84 remains an unconfirmed working assumption."
                arcpy.AddWarning(warning)
                logger.warning(warning)
            arcpy.AddMessage("[PASS] TRI CSV structure inspection completed.")
            logger.info("S3.07.01 TRI CSV structure inspection completed.")


            # S3.07.02 - Reporting Year and Facility ID Validation
            arcpy.AddMessage("Validating TRI reporting years and facility identifiers...")
            logger.info("S3.07.02 TRI reporting year and facility ID validation started.")
            tri_id_counts = {}
            tri_identity_errors = []
            tri_validated_records = 0
            with open(tri_csv, "r", encoding="utf-8-sig", newline="") as csv_file:
                reader = csv.DictReader(csv_file, strict=True)
                for row in reader:
                    values = {target: row[source].strip() for source, target in tri_field_map.items()}
                    facility_id = values["TRI_ID"]
                    # EPA documents a 15-character facility ID; enforce the observed
                    # uppercase ASCII alphanumeric format for this project input.
                    valid_id = (len(facility_id) == 15 and facility_id.isascii()
                                and facility_id.isalnum() and facility_id == facility_id.upper())
                    if values["REPORT_YEAR"] != "2024" or values["STATE"].upper() != "TX" or not valid_id:
                        tri_identity_errors.append(reader.line_num)
                        continue
                    tri_validated_records += 1
                    tri_id_counts[facility_id] = tri_id_counts.get(facility_id, 0) + 1
            tri_repeated_ids = sum(count > 1 for count in tri_id_counts.values())
            tri_single_ids = sum(count == 1 for count in tri_id_counts.values())
            for name, value in (
                ("Valid 2024 Texas reporting records", tri_validated_records),
                ("Invalid year/state/ID records", len(tri_identity_errors)),
                ("Validated unique TRI IDs", len(tri_id_counts)),
                ("IDs with one reporting record", tri_single_ids),
                ("IDs with multiple reporting records", tri_repeated_ids),
                ("Records beyond one per ID", tri_validated_records - len(tri_id_counts)),
                ("Maximum reporting records per ID", max(tri_id_counts.values(), default=0))
            ):
                arcpy.AddMessage(f"{name}: {value}")
                logger.info("%s: %s", name, value)
            if tri_identity_errors:
                raise ValueError(f"Invalid TRI year/state/ID at CSV lines: {tri_identity_errors[:20]}")
            if (tri_validated_records != tri_record_count or set(tri_id_counts) != tri_unique_ids
                    or sum(tri_id_counts.values()) != tri_record_count
                    or tri_single_ids + tri_repeated_ids != len(tri_unique_ids)):
                raise ValueError("TRI facility identifier reconciliation failed.")
            arcpy.AddMessage("[PASS] TRI reporting year and facility ID validation completed.")
            logger.info("S3.07.02 TRI reporting year and facility ID validation completed.")


            # S3.07.03 - Coordinate and Datum Validation
            arcpy.AddMessage("Validating TRI coordinates and source datum...")
            logger.info("S3.07.03 TRI coordinate and datum validation started.")
            tri_coordinate_errors = []
            tri_coordinates_by_id = {}
            tri_coordinate_datums = {}
            tri_coordinate_records = 0
            tri_latitudes = []
            tri_longitudes = []
            # Conservative Texas bounding envelope, not a state polygon test.
            with open(tri_csv, "r", encoding="utf-8-sig", newline="") as csv_file:
                reader = csv.DictReader(csv_file, strict=True)
                for row in reader:
                    values = {target: row[source].strip() for source, target in tri_field_map.items()}
                    facility_id = values["TRI_ID"]
                    datum = values["SRC_DATUM"].upper() or "(blank)"
                    tri_coordinate_datums[datum] = tri_coordinate_datums.get(datum, 0) + 1
                    try:
                        latitude = float(values["LATITUDE"])
                        longitude = float(values["LONGITUDE"])
                    except (ValueError, TypeError):
                        tri_coordinate_errors.append((reader.line_num, "Non-numeric coordinate"))
                        continue
                    # Range comparisons also reject NaN and positive/negative infinity.
                    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
                        tri_coordinate_errors.append((reader.line_num, "Non-finite or invalid geographic coordinate"))
                        continue
                    if not (25 <= latitude <= 37 and -107 <= longitude <= -93):
                        tri_coordinate_errors.append((reader.line_num, "Outside Texas screening envelope"))
                        continue
                    tri_coordinate_records += 1
                    tri_latitudes.append(latitude)
                    tri_longitudes.append(longitude)
                    tri_coordinates_by_id.setdefault(facility_id, set()).add((longitude, latitude))
            tri_coordinate_conflicts = sorted(key for key, coords in tri_coordinates_by_id.items() if len(coords) != 1)
            for name, value in (
                ("Valid TRI coordinate records", tri_coordinate_records),
                ("Invalid TRI coordinate records", len(tri_coordinate_errors)),
                ("TRI IDs with valid coordinates", len(tri_coordinates_by_id)),
                ("TRI IDs with conflicting coordinates", len(tri_coordinate_conflicts)),
                ("Latitude range", (min(tri_latitudes, default=None), max(tri_latitudes, default=None))),
                ("Longitude range", (min(tri_longitudes, default=None), max(tri_longitudes, default=None))),
                ("TRI coordinate datum counts", tri_coordinate_datums)
            ):
                arcpy.AddMessage(f"{name}: {value}")
                logger.info("%s: %s", name, value)
            if tri_coordinate_errors or tri_coordinate_conflicts:
                raise ValueError(f"TRI coordinate QA failed. Invalid rows: {tri_coordinate_errors[:20]}; conflicting IDs: {tri_coordinate_conflicts[:20]}")
            if (tri_coordinate_records != tri_validated_records or set(tri_coordinates_by_id) != set(tri_id_counts)
                    or tri_coordinate_datums != tri_datum_counts):
                raise ValueError("TRI coordinate or datum reconciliation failed.")
            if tri_coordinate_datums == {"(blank)": tri_coordinate_records}:
                tri_source_wkid = 4326
                tri_datum_assumed = True
                arcpy.AddMessage("TRI input CRS: EPSG:4326 (assumed WGS84; source datum unconfirmed).")
                logger.warning("TRI input CRS EPSG:4326 is an unconfirmed working assumption.")
            elif tri_coordinate_datums == {"WGS84": tri_coordinate_records}:
                tri_source_wkid = 4326
                tri_datum_assumed = False
                arcpy.AddMessage("TRI input CRS: EPSG:4326 (reported WGS84).")
                logger.info("TRI input CRS EPSG:4326 reported as WGS84.")
            else:
                raise ValueError("TRI datum differs from the approved WGS84 assumption or is mixed; review before spatial conversion.")
            arcpy.AddMessage("[PASS] TRI coordinate and datum validation completed.")
            logger.info("S3.07.03 TRI coordinate and datum validation completed.")


            # S3.07.04 - Facility Deduplication
            arcpy.AddMessage("Deduplicating validated TRI facility records...")
            logger.info("S3.07.04 TRI facility deduplication started.")
            tri_facilities_by_id = {}
            tri_dedup_counts = {}
            tri_metadata_conflicts = set()
            with open(tri_csv, "r", encoding="utf-8-sig", newline="") as csv_file:
                reader = csv.DictReader(csv_file, strict=True)
                for row in reader:
                    values = {target: row[source].strip() for source, target in tri_field_map.items()}
                    facility_id = values["TRI_ID"]
                    values["LATITUDE"] = float(values["LATITUDE"])
                    values["LONGITUDE"] = float(values["LONGITUDE"])
                    if (values["LONGITUDE"], values["LATITUDE"]) not in tri_coordinates_by_id[facility_id]:
                        raise ValueError(f"TRI coordinates changed during deduplication: {facility_id}")
                    tri_dedup_counts[facility_id] = tri_dedup_counts.get(facility_id, 0) + 1
                    if facility_id not in tri_facilities_by_id:
                        tri_facilities_by_id[facility_id] = values
                    else:
                        previous = tri_facilities_by_id[facility_id]
                        for field, value in values.items():
                            if previous[field] != value:
                                tri_metadata_conflicts.add((facility_id, field))
            if tri_metadata_conflicts:
                raise ValueError(f"Conflicting facility metadata: {sorted(tri_metadata_conflicts)[:20]}")
            # Stable ordering makes subsequent point creation reproducible.
            tri_unique_facilities = [tri_facilities_by_id[key] for key in sorted(tri_facilities_by_id)]
            tri_dedup_harris = sum(item["COUNTY"].upper() == "HARRIS" for item in tri_unique_facilities)
            tri_dedup_missing_frs = sum(not item["FRS_ID"] for item in tri_unique_facilities)
            if (tri_dedup_counts != tri_id_counts or set(tri_facilities_by_id) != set(tri_coordinates_by_id)
                    or len(tri_unique_facilities) != len(tri_unique_ids)
                    or tri_dedup_harris != len(tri_harris_ids)):
                raise ValueError("TRI deduplication reconciliation failed.")
            for name, value in (
                ("Input TRI reporting records", sum(tri_dedup_counts.values())),
                ("Unique Texas facilities retained", len(tri_unique_facilities)),
                ("Additional reporting records collapsed", tri_record_count - len(tri_unique_facilities)),
                ("Reported Harris County facilities retained", tri_dedup_harris),
                ("Unique facilities with missing FRS ID", tri_dedup_missing_frs),
                ("Conflicting facility metadata pairs", len(tri_metadata_conflicts))
            ):
                arcpy.AddMessage(f"{name}: {value}")
                logger.info("%s: %s", name, value)
            arcpy.AddMessage("[PASS] TRI facility deduplication completed.")
            logger.info("S3.07.04 TRI facility deduplication completed.")


            # S3.07.05 - Geographic Point Generation
            arcpy.AddMessage("Creating or verifying geographic TRI facility points...")
            logger.info("S3.07.05 geographic point generation started.")
            tri_geo_points = os.path.join(working_gdb, "TRI_TX_Points_2024")
            tri_geo_sr = arcpy.SpatialReference(tri_source_wkid)
            tri_point_schema = [("REPORT_YEAR", "TEXT", 4), ("TRI_ID", "TEXT", 15),
                                ("FRS_ID", "TEXT", 20), ("FAC_NAME", "TEXT", 255),
                                ("ADDRESS", "TEXT", 255), ("CITY", "TEXT", 100),
                                ("COUNTY", "TEXT", 100), ("STATE", "TEXT", 2),
                                ("LATITUDE", "DOUBLE", None), ("LONGITUDE", "DOUBLE", None),
                                ("SRC_DATUM", "TEXT", 20)]
            tri_point_fields = [name for name, kind, length in tri_point_schema]
            tri_expected_points = {item["TRI_ID"]: item for item in tri_unique_facilities}
            for item in tri_unique_facilities:
                for name, kind, length in tri_point_schema:
                    if length is not None and len(item[name]) > length:
                        raise ValueError(f"TRI field exceeds output length: {name}")
            tri_created_points = False
            try:
                if not arcpy.Exists(tri_geo_points):
                    tri_create_result = arcpy.management.CreateFeatureclass(
                        working_gdb, "TRI_TX_Points_2024", "POINT", spatial_reference=tri_geo_sr)
                    tri_created_points = True
                    for name, kind, length in tri_point_schema:
                        kwargs = {"field_length": length} if length is not None else {}
                        tri_field_result = arcpy.management.AddField(tri_geo_points, name, kind, **kwargs)
                    with arcpy.da.InsertCursor(tri_geo_points, tri_point_fields + ["SHAPE@XY"]) as cursor:
                        for item in tri_unique_facilities:
                            cursor.insertRow([item[name] if item[name] != "" else None for name in tri_point_fields]
                                             + [(item["LONGITUDE"], item["LATITUDE"])])
                desc = arcpy.Describe(tri_geo_points)
                if desc.shapeType != "Point" or desc.spatialReference.factoryCode != tri_source_wkid:
                    raise ValueError("Existing TRI point geometry type or CRS is incorrect.")
                actual_fields = {field.name: field for field in arcpy.ListFields(tri_geo_points)}
                for name, kind, length in tri_point_schema:
                    field = actual_fields.get(name)
                    if field is None or field.type != ("String" if kind == "TEXT" else "Double"):
                        raise ValueError(f"TRI point schema mismatch: {name}")
                    if length is not None and field.length < length:
                        raise ValueError(f"TRI point field length mismatch: {name}")
                tri_seen_points = set()
                with arcpy.da.SearchCursor(tri_geo_points, tri_point_fields + ["SHAPE@XY"]) as cursor:
                    for row in cursor:
                        facility_id = row[1]
                        if facility_id in tri_seen_points or facility_id not in tri_expected_points:
                            raise ValueError(f"Unexpected or duplicate TRI point ID: {facility_id}")
                        item = tri_expected_points[facility_id]
                        for name, value in zip(tri_point_fields, row[:-1]):
                            if (value if value is not None else "") != item[name]:
                                raise ValueError(f"TRI point attribute mismatch: {facility_id}, {name}")
                        xy = row[-1]
                        if xy is None or not all(v is not None for v in xy) or not (
                                abs(xy[0] - item["LONGITUDE"]) <= 1e-7 and
                                abs(xy[1] - item["LATITUDE"]) <= 1e-7):
                            raise ValueError(f"TRI point geometry mismatch: {facility_id}")
                        tri_seen_points.add(facility_id)
                tri_point_count_result = arcpy.management.GetCount(tri_geo_points)
                tri_point_count = int(tri_point_count_result.getOutput(0))
                if tri_seen_points != set(tri_expected_points) or tri_point_count != len(tri_expected_points):
                    raise ValueError("TRI point count or ID reconciliation failed.")
            except Exception:
                # Only remove an output created by this execution; preserve existing data.
                if tri_created_points and arcpy.Exists(tri_geo_points):
                    try:
                        tri_delete_result = arcpy.management.Delete(tri_geo_points)
                    except Exception:
                        logger.exception("Could not clean up newly created TRI point output.")
                raise
            for name, value in (("TRI geographic point output", tri_geo_points),
                                ("TRI geographic point count", tri_point_count),
                                ("TRI geographic CRS WKID", tri_source_wkid),
                                ("TRI source datum assumed", tri_datum_assumed),
                                ("TRI point output action", "Created" if tri_created_points else "Verified existing")):
                arcpy.AddMessage(f"{name}: {value}")
                logger.info("%s: %s", name, value)
            arcpy.AddMessage("[PASS] TRI geographic point generation completed.")
            logger.info("S3.07.05 TRI geographic point generation completed.")


            # S3.07.06 - Spatial Projection
            arcpy.AddMessage("Projecting or verifying Texas TRI facility points...")
            logger.info("S3.07.06 spatial projection started.")
            tri_projected_points = os.path.join(working_gdb, "TRI_TX_Points_2024_Projected")
            tri_target_sr = arcpy.SpatialReference(26915)
            tri_extent = arcpy.Describe(tri_geo_points).extent
            tri_transformations = arcpy.ListTransformations(tri_geo_sr, tri_target_sr, tri_extent)
            if not tri_transformations:
                raise ValueError("No applicable WGS84 to NAD83 transformation found.")
            tri_transformation = tri_transformations[0]
            arcpy.AddMessage(f"TRI geographic transformation: {tri_transformation}")
            logger.info("TRI transformation candidates: %s; selected: %s", tri_transformations, tri_transformation)
            tri_created_projected = False
            try:
                if not arcpy.Exists(tri_projected_points):
                    tri_created_projected = True
                    project_result = arcpy.management.Project(tri_geo_points, tri_projected_points,
                                             tri_target_sr, tri_transformation)
                tri_proj_desc = arcpy.Describe(tri_projected_points)
                if (tri_proj_desc.shapeType != "Point" or
                        tri_proj_desc.spatialReference.factoryCode != 26915 or
                        tri_proj_desc.spatialReference.linearUnitName.lower() != "meter"):
                    raise ValueError("TRI projected geometry or CRS mismatch.")
                tri_projected_fields = {f.name: f for f in arcpy.ListFields(tri_projected_points)}
                for name, kind, length in tri_point_schema:
                    field = tri_projected_fields.get(name)
                    if (field is None or field.type != ("String" if kind == "TEXT" else "Double") or
                            (length is not None and field.length < length)):
                        raise ValueError(f"Projected TRI schema mismatch: {name}")
                tri_projected_seen = set()
                tri_max_projection_error = 0.0
                with arcpy.da.SearchCursor(tri_geo_points, ["TRI_ID", "SHAPE@"]) as cursor:
                    tri_expected_projected = {key: geom.projectAs(tri_target_sr, tri_transformation).firstPoint
                                              for key, geom in cursor}
                with arcpy.da.SearchCursor(tri_projected_points, tri_point_fields + ["SHAPE@XY"]) as cursor:
                    for row in cursor:
                        key = row[1]
                        if key in tri_projected_seen or key not in tri_expected_points:
                            raise ValueError(f"Unexpected or duplicate projected TRI ID: {key}")
                        for name, value in zip(tri_point_fields, row[:-1]):
                            if (value if value is not None else "") != tri_expected_points[key][name]:
                                raise ValueError(f"Projected TRI attribute mismatch: {key}, {name}")
                        xy = row[-1]
                        expected = tri_expected_projected[key]
                        if xy is None or expected is None or not all(v is not None for v in xy):
                            raise ValueError(f"Null projected TRI geometry: {key}")
                        error = ((xy[0] - expected.X)**2 + (xy[1] - expected.Y)**2)**0.5
                        if not error <= 0.01:
                            raise ValueError(f"Projected TRI geometry mismatch: {key}, {error} m")
                        tri_max_projection_error = max(tri_max_projection_error, error)
                        tri_projected_seen.add(key)
                tri_projected_count = int(arcpy.management.GetCount(tri_projected_points).getOutput(0))
                if tri_projected_seen != set(tri_expected_points) or tri_projected_count != tri_point_count:
                    raise ValueError("Projected TRI count or ID reconciliation failed.")
            except Exception:
                if tri_created_projected and arcpy.Exists(tri_projected_points):
                    try:
                        delete_result = arcpy.management.Delete(tri_projected_points)
                    except Exception:
                        logger.exception("Could not clean up newly created projected TRI output.")
                raise
            # Projection consistency is not a test of planar distance distortion.
            for name, value in (("TRI projected output", tri_projected_points),
                                ("TRI projected point count", tri_projected_count),
                                ("TRI projected CRS WKID", 26915),
                                ("TRI projected linear unit", "Meter"),
                                ("Maximum projection reconciliation error (m)", tri_max_projection_error),
                                ("TRI projected output action", "Created" if tri_created_projected else "Verified existing")):
                arcpy.AddMessage(f"{name}: {value}")
                logger.info("%s: %s", name, value)
            arcpy.AddWarning("Texas-wide UTM Zone 15N distance distortion remains to be assessed before proximity analysis.")
            logger.warning("Texas-wide UTM Zone 15N distance distortion assessment pending.")
            arcpy.AddMessage("[PASS] TRI spatial projection completed.")
            logger.info("S3.07.06 TRI spatial projection completed.")


            # S3.07.07 - County Spatial Validation
            arcpy.AddMessage("Creating or verifying Harris County boundary and spatial TRI subset...")
            logger.info("S3.07.07 county spatial validation started.")
            harris_boundary = os.path.join(working_gdb, "Harris_Boundary")
            tri_harris_points = os.path.join(working_gdb, "TRI_Harris_Points_2024")
            county_created = []
            try:
                # Build an independent reference union for safe rerun validation.
                county_reference = None
                with arcpy.da.SearchCursor(projected_tracts, ["SHAPE@"]) as cursor:
                    for (geom,) in cursor:
                        if geom is None or geom.pointCount == 0:
                            raise ValueError("Empty tract geometry in county boundary input.")
                        county_reference = geom if county_reference is None else county_reference.union(geom)
                if county_reference is None or county_reference.area <= 0:
                    raise ValueError("Invalid county reference union.")
                if not arcpy.Exists(harris_boundary):
                    county_created.append(harris_boundary)
                    county_dissolve_result = arcpy.management.Dissolve(
                        projected_tracts, harris_boundary, multi_part="MULTI_PART")
                county_desc = arcpy.Describe(harris_boundary)
                if (county_desc.shapeType != "Polygon" or county_desc.spatialReference.factoryCode != 26915
                        or int(arcpy.management.GetCount(harris_boundary)[0]) != 1):
                    raise ValueError("County boundary schema, CRS or feature count mismatch.")
                with arcpy.da.SearchCursor(harris_boundary, ["SHAPE@"]) as cursor:
                    county_geometry = next(cursor)[0]
                if county_geometry is None or county_geometry.area <= 0:
                    raise ValueError("Empty county boundary geometry.")
                county_difference = county_geometry.symmetricDifference(county_reference).area
                # Allow small overlay differences from geodatabase XY precision.
                if not county_difference <= 1.0:
                    raise ValueError(f"County boundary symmetric difference exceeds 1 square meter: {county_difference}")
                county_spatial_ids = set()
                county_edge_ids = set()
                county_expected_rows = {}
                with arcpy.da.SearchCursor(tri_projected_points, tri_point_fields + ["SHAPE@"]) as cursor:
                    for row in cursor:
                        geom = row[-1]
                        if geom is None or geom.pointCount == 0:
                            raise ValueError(f"Empty TRI geometry: {row[1]}")
                        # Include points on the boundary in spatial membership.
                        if not county_geometry.disjoint(geom):
                            county_spatial_ids.add(row[1])
                            county_expected_rows[row[1]] = row
                            if county_geometry.touches(geom):
                                county_edge_ids.add(row[1])
                if not county_spatial_ids:
                    raise ValueError("No TRI points intersect the Harris County boundary.")
                if not arcpy.Exists(tri_harris_points):
                    county_created.append(tri_harris_points)
                    county_copy_result = arcpy.management.CreateFeatureclass(
                        working_gdb, "TRI_Harris_Points_2024", "POINT",
                        template=tri_projected_points, spatial_reference=tri_target_sr)
                    with arcpy.da.InsertCursor(tri_harris_points, tri_point_fields + ["SHAPE@"]) as cursor:
                        for key in sorted(county_spatial_ids):
                            cursor.insertRow(county_expected_rows[key])
                subset_desc = arcpy.Describe(tri_harris_points)
                if subset_desc.shapeType != "Point" or subset_desc.spatialReference.factoryCode != 26915:
                    raise ValueError("Harris TRI subset geometry or CRS mismatch.")
                county_seen = set()
                with arcpy.da.SearchCursor(tri_harris_points, tri_point_fields + ["SHAPE@"]) as cursor:
                    for row in cursor:
                        key = row[1]
                        if key in county_seen or key not in county_expected_rows:
                            raise ValueError(f"Unexpected or duplicate Harris TRI ID: {key}")
                        expected = county_expected_rows[key]
                        if tuple(row[:-1]) != tuple(expected[:-1]) or row[-1] is None or not row[-1].equals(expected[-1]):
                            raise ValueError(f"Harris TRI subset attribute or geometry mismatch: {key}")
                        county_seen.add(key)
                if county_seen != county_spatial_ids or int(arcpy.management.GetCount(tri_harris_points)[0]) != len(county_seen):
                    raise ValueError("Harris TRI subset count or ID reconciliation failed.")
                county_reported_ids = {item["TRI_ID"] for item in tri_unique_facilities if item["COUNTY"].upper() == "HARRIS"}
                county_reported_only = county_reported_ids - county_spatial_ids
                county_spatial_only = county_spatial_ids - county_reported_ids
                county_agree_ids = county_reported_ids & county_spatial_ids
                for name, value in (
                    ("Harris boundary output action", "Created" if harris_boundary in county_created else "Verified existing"),
                    ("Harris boundary CRS WKID", 26915),
                    ("Harris boundary symmetric difference (m2)", county_difference),
                    ("Reported Harris facility IDs", len(county_reported_ids)),
                    ("Spatial Harris facility IDs", len(county_spatial_ids)),
                    ("Reported and spatial Harris IDs", len(county_agree_ids)),
                    ("Reported Harris only", len(county_reported_only)),
                    ("Spatial Harris only", len(county_spatial_only)),
                    ("Boundary-touching facility IDs", len(county_edge_ids)),
                    ("Harris TRI subset output action", "Created" if tri_harris_points in county_created else "Verified existing"),
                    ("Texas projected facilities retained", tri_projected_count)):
                    arcpy.AddMessage(f"{name}: {value}")
                    logger.info("%s: %s", name, value)
                logger.info("Reported-only IDs: %s; spatial-only IDs: %s; boundary IDs: %s",
                            sorted(county_reported_only), sorted(county_spatial_only), sorted(county_edge_ids))
                if county_reported_only or county_spatial_only:
                    arcpy.AddWarning("Reported and spatial county membership differ; review IDs in execution log. No Texas facilities excluded.")
            except Exception:
                for path in reversed(county_created):
                    if arcpy.Exists(path):
                        try:
                            delete_result = arcpy.management.Delete(path)
                        except Exception:
                            logger.exception("Could not clean up newly created county output: %s", path)
                raise
            arcpy.AddMessage("[PASS] TRI county spatial validation completed.")
            logger.info("S3.07.07 TRI county spatial validation completed.")


            # S3.07.08 - Final TRI Quality Assurance
            arcpy.AddMessage("Running final TRI quality assurance...")
            logger.info("S3.07.08 final TRI QA started.")
            # Reconcile the planned permanent unique-facility table with the validated CSV.
            tri_unique_table = os.path.join(working_gdb, "TRI_TX_Unique_2024")
            tri_qa_created = False
            try:
                if not arcpy.Exists(tri_unique_table):
                    tri_qa_created = True
                    tri_table_result = arcpy.management.CreateTable(working_gdb, "TRI_TX_Unique_2024")
                    for name, kind, length in tri_point_schema:
                        kwargs = {"field_length": length} if length is not None else {}
                        tri_table_field_result = arcpy.management.AddField(tri_unique_table, name, kind, **kwargs)
                    with arcpy.da.InsertCursor(tri_unique_table, tri_point_fields) as cursor:
                        for item in tri_unique_facilities:
                            cursor.insertRow([item[name] if item[name] != "" else None for name in tri_point_fields])
                table_fields = {f.name: f for f in arcpy.ListFields(tri_unique_table)}
                for name, kind, length in tri_point_schema:
                    field = table_fields.get(name)
                    if field is None or field.type != {"TEXT": "String", "DOUBLE": "Double"}[kind] or (length is not None and field.length < length):
                        raise ValueError(f"Unique TRI table schema mismatch: {name}")
                table_ids = set()
                with arcpy.da.SearchCursor(tri_unique_table, tri_point_fields) as cursor:
                    for row in cursor:
                        key = row[1]
                        if key in table_ids or key not in tri_expected_points:
                            raise ValueError(f"Unexpected or duplicate unique-table TRI ID: {key}")
                        if any((value if value is not None else "") != tri_expected_points[key][name] for name, value in zip(tri_point_fields, row)):
                            raise ValueError(f"Unique TRI table attribute mismatch: {key}")
                        table_ids.add(key)
                if not (table_ids == tri_seen_points == tri_projected_seen == set(tri_facilities_by_id)):
                    raise ValueError("Final Texas TRI ID reconciliation failed.")
                if county_seen != county_spatial_ids or not county_seen <= table_ids:
                    raise ValueError("Final Harris subset reconciliation failed.")
                if sum(tri_dedup_counts.values()) != tri_record_count:
                    raise ValueError("Final TRI reporting record reconciliation failed.")
                # Check actual geometry validity without repairing or modifying source data.
                qa_inputs = [projected_tracts, svi_output, harris_boundary, tri_geo_points, tri_projected_points, tri_harris_points]
                for qa_input in qa_inputs:
                    qa_temp = arcpy.CreateUniqueName("TRI_Geometry_QA", arcpy.env.scratchGDB)
                    try:
                        qa_geometry_result = arcpy.management.CheckGeometry(qa_input, qa_temp, "ESRI")
                        qa_count_result = arcpy.management.GetCount(qa_temp)
                        qa_problem_count = int(qa_count_result.getOutput(0))
                        arcpy.AddMessage(f"Geometry problems ({os.path.basename(qa_input)}): {qa_problem_count}")
                        logger.info("Geometry problems (%s): %s", qa_input, qa_problem_count)
                        if qa_problem_count:
                            with arcpy.da.SearchCursor(qa_temp, ["FEATURE_ID", "PROBLEM"]) as cursor:
                                for row in cursor:
                                    logger.error("Geometry issue: %s %s", qa_input, row)
                            raise ValueError(f"Geometry QA failed for {qa_input}; review execution log. No repair applied.")
                    finally:
                        if arcpy.Exists(qa_temp):
                            delete_result = arcpy.management.Delete(qa_temp)
                for name, value in (("Unique TRI table count", len(table_ids)),
                                    ("Unique TRI table action", "Created" if tri_qa_created else "Verified existing"),
                                    ("Final Texas facility count", len(table_ids)),
                                    ("Final spatial Harris facility count", len(county_seen)),
                                    ("County membership discrepancies", len(county_reported_only | county_spatial_only)),
                                    ("Selected geographic transformation", tri_transformation)):
                    arcpy.AddMessage(f"{name}: {value}")
                    logger.info("%s: %s", name, value)
            except Exception:
                if tri_qa_created and arcpy.Exists(tri_unique_table):
                    try:
                        delete_result = arcpy.management.Delete(tri_unique_table)
                    except Exception:
                        logger.exception("Could not clean up newly created unique TRI table.")
                raise
            arcpy.AddWarning("Distance distortion QA pending: compare planar and geodesic distances using actual tract INSIDE points before accepting proximity metrics.")
            logger.warning("Distance distortion QA deferred to S3.08 representative-point analysis; source datum remains unconfirmed.")
            arcpy.AddMessage("[PASS] Final TRI data preparation quality assurance completed.")
            logger.info("S3.07.08 final TRI data preparation QA completed.")


            # S3.08.01 - Census tract representative inside points
            arcpy.AddMessage("Creating or verifying tract representative inside points...")
            logger.info("S3.08.01 tract representative point generation started.")
            tract_points = os.path.join(working_gdb, "Harris_Tract_Points")
            tract_point_created = False
            tract_polygons = {}
            with arcpy.da.SearchCursor(projected_tracts, ["GEOID", "OID@", "SHAPE@"]) as cursor:
                for geoid, oid, geom in cursor:
                    if not geoid or geoid in tract_polygons or geom is None or geom.pointCount == 0:
                        raise ValueError(f"Invalid source tract for inside point: {geoid}")
                    tract_polygons[geoid] = (oid, geom)
            if len(tract_polygons) != expected_tract_count:
                raise ValueError("Representative point source tract count mismatch.")
            try:
                if not arcpy.Exists(tract_points):
                    tract_point_created = True
                    # Explicitly control output CRS and avoid inherited processing extent.
                    with arcpy.EnvManager(outputCoordinateSystem=arcpy.SpatialReference(26915), extent=None):
                        feature_to_point_result = arcpy.management.FeatureToPoint(projected_tracts, tract_points, "INSIDE")
                point_desc = arcpy.Describe(tract_points)
                if point_desc.shapeType != "Point" or point_desc.spatialReference.factoryCode != 26915:
                    raise ValueError("Representative point geometry type or CRS mismatch.")
                tract_point_seen = set()
                with arcpy.da.SearchCursor(tract_points, ["GEOID", "ORIG_FID", "SHAPE@"]) as cursor:
                    for geoid, source_oid, geom in cursor:
                        if geoid in tract_point_seen or geoid not in tract_polygons:
                            raise ValueError(f"Duplicate or unexpected representative point GEOID: {geoid}")
                        expected_oid, polygon = tract_polygons[geoid]
                        if source_oid != expected_oid or geom is None or geom.pointCount != 1:
                            raise ValueError(f"Invalid representative point lineage or geometry: {geoid}")
                        if not polygon.contains(geom):
                            raise ValueError(f"Representative point not strictly inside its tract: {geoid}")
                        tract_point_seen.add(geoid)
                if tract_point_seen != set(tract_polygons) or int(arcpy.management.GetCount(tract_points)[0]) != len(tract_point_seen):
                    raise ValueError("Representative point GEOID coverage or count mismatch.")
                for name, value in (("Tract representative point output", tract_points),
                                    ("Tract representative point count", len(tract_point_seen)),
                                    ("Tract representative point CRS WKID", 26915),
                                    ("Tract representative points inside own polygon", len(tract_point_seen)),
                                    ("Tract representative point output action", "Created" if tract_point_created else "Verified existing")):
                    arcpy.AddMessage(f"{name}: {value}")
                    logger.info("%s: %s", name, value)
            except Exception:
                if tract_point_created and arcpy.Exists(tract_points):
                    try:
                        delete_result = arcpy.management.Delete(tract_points)
                    except Exception:
                        logger.exception("Could not clean up newly created representative points.")
                raise
            arcpy.AddMessage("[PASS] Tract representative inside point generation completed.")
            logger.info("S3.08.01 tract representative inside point generation completed; points are not population weighted.")


            # S3.08.02 - Distance validation and independent reference calculations
            import math
            import uuid
            def prox_log(message):
                arcpy.AddMessage(message)
                logger.info(message)
            prox_log('S3.08.02 - Planar versus geodesic distance validation')
            with arcpy.da.SearchCursor(tract_points, ['OID@', 'GEOID', 'SHAPE@XY']) as cursor:
                prox_tracts = {oid: (g, xy) for oid, g, xy in cursor}
            with arcpy.da.SearchCursor(tri_projected_points, ['OID@', 'TRI_ID', 'SHAPE@XY']) as cursor:
                prox_facilities = {oid: (key, xy) for oid, key, xy in cursor}
            if len(prox_tracts) != expected_tract_count or len(prox_facilities) != 1950:
                raise ValueError('Proximity input count mismatch.')
            prox_nearest = {}
            prox_pairs = {}
            for oid, (g, (x, y)) in prox_tracts.items():
                distances = [(math.hypot(x-fx, y-fy), fid) for fid, (_, (fx, fy)) in prox_facilities.items()]
                prox_nearest[oid] = min(d for d, fid in distances)
                prox_pairs.update({(oid, fid): d for d, fid in distances if d <= 5000})
            def prox_read_near(path, closest):
                result = {}
                with arcpy.da.SearchCursor(path, ['IN_FID', 'NEAR_FID', 'NEAR_DIST']) as cursor:
                    for a, b, d in cursor:
                        key = a if closest else (a, b)
                        if a not in prox_tracts or b not in prox_facilities or key in result or d is None or not math.isfinite(d) or d < 0:
                            raise ValueError('Invalid near table relationship: ' + str(key))
                        result[key] = (b, d) if closest else d
                return result
            def prox_generate(path, closest, method):
                with arcpy.EnvManager(extent=None, outputCoordinateSystem=arcpy.SpatialReference(26915)):
                    generate_near_table_result = arcpy.analysis.GenerateNearTable(tract_points, tri_projected_points, path,
                        '' if closest else '5 Kilometers', 'NO_LOCATION', 'NO_ANGLE',
                        'CLOSEST' if closest else 'ALL', 0, method, 'Meters')
            prox_scratch = []
            try:
                for closest in (True, False):
                    path = os.path.join(arcpy.env.scratchGDB, 'ej_geo_' + uuid.uuid4().hex[:16])
                    prox_scratch.append(path)
                    prox_generate(path, closest, 'GEODESIC')
                geo_nearest = prox_read_near(prox_scratch[0], True)
                geo_pairs = prox_read_near(prox_scratch[1], False)
                if set(geo_nearest) != set(prox_tracts):
                    raise ValueError('Geodesic nearest coverage mismatch.')
                # Compare distances to the same facility, including when nearest identity changes.
                max_relative = 0.0
                max_absolute = 0.0
                nearest_changes = 0
                for oid, (fid, gd) in geo_nearest.items():
                    x, y = prox_tracts[oid][1]
                    fx, fy = prox_facilities[fid][1]
                    pd = math.hypot(x-fx, y-fy)
                    nearest_changes += int(pd > prox_nearest[oid] + 0.001)
                    max_absolute = max(max_absolute, abs(pd-gd))
                    max_relative = max(max_relative, abs(pd-gd)/max(gd, 1.0))
                for (oid, fid), gd in geo_pairs.items():
                    x, y = prox_tracts[oid][1]
                    fx, fy = prox_facilities[fid][1]
                    pd = math.hypot(x-fx, y-fy)
                    max_absolute = max(max_absolute, abs(pd-gd))
                    max_relative = max(max_relative, abs(pd-gd)/max(gd, 1.0))
                prox_log(f'Maximum planar/geodesic absolute difference (m): {max_absolute:.6f}')
                prox_log(f'Maximum relative difference (1 m denominator floor): {max_relative:.6%}')
                prox_log(f'Nearest facility identity differences: {nearest_changes}')
                for radius in (1000, 3000, 5000):
                    pset = {k for k,d in prox_pairs.items() if d <= radius}
                    gset = {k for k,d in geo_pairs.items() if d <= radius}
                    diff = pset ^ gset
                    prox_log(f'Planar/geodesic membership differences at {radius} m: {len(diff)}')
                    for a,b in sorted(diff):
                        logger.info('Threshold discrepancy %s m: GEOID=%s TRI_ID=%s planar=%s geodesic=%s', radius, prox_tracts[a][0], prox_facilities[b][0], prox_pairs.get((a,b)), geo_pairs.get((a,b)))
                    if diff:
                        arcpy.AddWarning(f'{radius} m threshold membership differs; approved planar method retained subject to distance QA.')
                if max_relative > 0.005:
                    raise ValueError('Distance distortion exceeds provisional 0.5% QA tolerance; review before proximity analysis.')
            finally:
                for path in prox_scratch:
                    if arcpy.Exists(path):
                        delete_result = arcpy.management.Delete(path)
            prox_log('[PASS] S3.08.02 distance validation completed.')

            # S3.08.03 and S3.08.04 - Permanent near tables with independent validation
            def prox_verify_near(name, closest):
                path = os.path.join(working_gdb, name)
                created = not arcpy.Exists(path)
                try:
                    if created:
                        prox_generate(path, closest, 'PLANAR')
                    rows = prox_read_near(path, closest)
                    if closest:
                        if set(rows) != set(prox_nearest):
                            raise ValueError('Nearest relationship coverage mismatch.')
                        for oid, (fid, d) in rows.items():
                            x,y = prox_tracts[oid][1]
                            fx,fy = prox_facilities[fid][1]
                            if abs(d-prox_nearest[oid]) > 0.001 or abs(d-math.hypot(x-fx,y-fy)) > 0.001:
                                raise ValueError('Nearest distance mismatch.')
                    else:
                        if set(rows) != set(prox_pairs) or any(abs(d-prox_pairs[k]) > 0.001 for k,d in rows.items()):
                            raise ValueError('Within-5-km relationship mismatch.')
                    prox_log(f'{name}: {len(rows)} relationships; ' + ('Created' if created else 'Verified existing'))
                    return rows
                except Exception:
                    if created and arcpy.Exists(path):
                        delete_result = arcpy.management.Delete(path)
                    raise
            prox_log('S3.08.03 - Nearest facility distance')
            nearest_rows = prox_verify_near('Near_Closest', True)
            prox_log('[PASS] S3.08.03 nearest facility distance completed.')
            prox_log('S3.08.04 - Facility relationships within 5 km')
            within_rows = prox_verify_near('Near_Within_5KM', False)
            prox_log('[PASS] S3.08.04 facility relationships completed.')

            # S3.08.05 - Nested counts, using independently reconciled planar distances
            grouped_distances = {oid: [] for oid in prox_tracts}
            for (oid, fid), d in sorted(prox_pairs.items()):
                grouped_distances[oid].append(d)
            prox_counts = {oid: tuple(sum(d <= r for d in ds) for r in (1000,3000,5000)) for oid,ds in grouped_distances.items()}
            if any(not 0 <= a <= b <= c <= len(prox_facilities) for a,b,c in prox_counts.values()) or sum(c for a,b,c in prox_counts.values()) != len(within_rows):
                raise ValueError('Nested facility count reconciliation failed.')
            prox_log(f'Facility relationship totals (1, 3, 5 km): {tuple(sum(v[i] for v in prox_counts.values()) for i in range(3))}')
            prox_log('[PASS] S3.08.05 facility counts completed.')

            # S3.08.06 - Weighted score, average-rank normalization and tie-preserving classes
            prox_raw = {prox_tracts[oid][0]: math.fsum(1/max(d/1000, 0.1) for d in ds) for oid,ds in grouped_distances.items()}
            prox_norm = {g: v/100 for g,v in percentile_ranks(prox_raw).items()}
            prox_thresholds = [linear_quantile(prox_norm.values(), q) for q in (0.2,0.4,0.6,0.8)]
            prox_labels = ('Very Low','Low','Moderate','High','Very High')
            prox_expected = {}
            for oid,(g,xy) in prox_tracts.items():
                a,b,c = prox_counts[oid]
                raw,norm = prox_raw[g],prox_norm[g]
                cls = 1 + sum(norm > t for t in prox_thresholds)
                if not math.isfinite(raw) or not 0 <= raw <= 10*c+1e-9 or (raw == 0) != (c == 0) or not 0 <= norm <= 1:
                    raise ValueError('Invalid proximity score: '+g)
                prox_expected[g] = (prox_nearest[oid]/1000,a,b,c,raw,norm,cls,prox_labels[cls-1])
            prox_log(f'Raw proximity range: {min(prox_raw.values())} to {max(prox_raw.values())}')
            prox_log(f'Zero raw proximity tracts: {sum(v == 0 for v in prox_raw.values())}')
            prox_log(f'Normalized proximity range: {min(prox_norm.values())} to {max(prox_norm.values())}')
            prox_log(f'IPI quantile thresholds: {prox_thresholds}')
            prox_log(f'IPI class counts: {[sum(v[6]==c for v in prox_expected.values()) for c in range(1,6)]}')
            if len(set(prox_thresholds)) != 4:
                arcpy.AddWarning('Duplicate IPI quantile thresholds; ties preserved.')
            prox_log('[PASS] S3.08.06 weighted proximity and classification completed.')

            # S3.08.07 - Permanent GEOID-keyed proximity table
            prox_table = os.path.join(working_gdb,'Tract_Proximity_Table')
            prox_schema = [('GEOID','TEXT',11),('NEAR_KM','DOUBLE',None),('TRI_N1KM','LONG',None),('TRI_N3KM','LONG',None),('TRI_N5KM','LONG',None),('TRI_PROX','DOUBLE',None),('TRI_NORM','DOUBLE',None),('IPI_CLASS','SHORT',None),('IPI_LABEL','TEXT',20)]
            prox_fields = [f[0] for f in prox_schema]
            prox_created = not arcpy.Exists(prox_table)
            try:
                if prox_created:
                    create_table_result = arcpy.management.CreateTable(working_gdb,'Tract_Proximity_Table')
                    for name,typ,length in prox_schema:
                        if length:
                            add_field_result = arcpy.management.AddField(prox_table,name,typ,field_length=length)
                        else:
                            add_field_result = arcpy.management.AddField(prox_table,name,typ)
                    with arcpy.da.InsertCursor(prox_table,prox_fields) as cursor:
                        for g,v in sorted(prox_expected.items()):
                            cursor.insertRow((g,)+v)
                field_map = {f.name:f for f in arcpy.ListFields(prox_table)}
                type_map = {'TEXT':'String','DOUBLE':'Double','LONG':'Integer','SHORT':'SmallInteger'}
                for name,typ,length in prox_schema:
                    if name not in field_map or field_map[name].type != type_map[typ] or (length and field_map[name].length < length):
                        raise ValueError('Proximity table schema mismatch: '+name)
                seen = set()
                with arcpy.da.SearchCursor(prox_table,prox_fields) as cursor:
                    for g,*values in cursor:
                        if g in seen or g not in prox_expected:
                            raise ValueError('Unexpected proximity GEOID: '+str(g))
                        for actual,expected in zip(values,prox_expected[g]):
                            if isinstance(expected,float):
                                if actual is None or not math.isclose(actual,expected,rel_tol=1e-10,abs_tol=1e-10):
                                    raise ValueError('Proximity value mismatch: '+g)
                            elif actual != expected:
                                raise ValueError('Proximity attribute mismatch: '+g)
                        seen.add(g)
                if seen != set(prox_expected) or len(seen) != expected_tract_count:
                    raise ValueError('Proximity table coverage mismatch.')
                prox_log('Tract_Proximity_Table action: '+('Created' if prox_created else 'Verified existing'))
                prox_log('[PASS] S3.08.07 proximity table generation completed.')
                # S3.08.08 - Integrated final QA
                if set(prox_expected) != set(tract_polygons) or abs(math.fsum(prox_norm.values())/len(prox_norm)-0.5)>1e-10:
                    raise ValueError('Final proximity coverage or average rank mismatch.')
                prox_log(f'Final proximity records: {len(seen)}')
                prox_log(f'Nearest distance range (km): {min(v[0] for v in prox_expected.values())} to {max(v[0] for v in prox_expected.values())}')
                prox_log(f'Final nearest relationships: {len(nearest_rows)}')
                prox_log(f'Final within-5-km relationships: {len(within_rows)}')
                prox_log(f'Final IPI class counts: {[sum(v[6]==c for v in prox_expected.values()) for c in range(1,6)]}')
                prox_log('[PASS] S3.08.08 Final industrial proximity quality assurance completed.')
            except Exception:
                if prox_created and arcpy.Exists(prox_table):
                    delete_result = arcpy.management.Delete(prox_table)
                raise

            # S3.09.01 - Integrate validated SVI and proximity by GEOID
            prox_log('S3.09.01 - Combined input reconciliation')
            ej_svi = {}
            with arcpy.da.SearchCursor(svi_output, ['GEOID','SVI','SVI_CLASS','DATA_COMPLETE']) as cursor:
                for g,s,c,complete in cursor:
                    if g in ej_svi or g not in prox_expected:
                        raise ValueError('Unexpected combined GEOID: '+str(g))
                    if g in incomplete_geoids:
                        if s is not None or c is not None:
                            raise ValueError('Incomplete SVI not null: '+g)
                    elif s is None or not math.isfinite(s) or not 0 <= s <= 100 or c not in range(1,6):
                        raise ValueError('Invalid SVI: '+g)
                    ej_svi[g] = (s,c)
            if set(ej_svi) != set(prox_expected):
                raise ValueError('Combined GEOID coverage mismatch.')
            ej_valid = {g for g,(s,c) in ej_svi.items() if s is not None}
            if ej_valid != set(valid_svi) or len(ej_valid) < 2:
                raise ValueError('Combined valid population mismatch.')
            prox_log('[PASS] S3.09.01 combined input reconciliation completed.')

            # S3.09.02 - Bivariate levels and priority flags
            def ej_level(c):
                return 1 if c <= 2 else 2 if c == 3 else 3
            ej_categories = {}
            ej_scores = {}
            for g in sorted(ej_valid):
                s,c = ej_svi[g]
                p = prox_expected[g]
                ic = p[6]
                sl,il = ej_level(c),ej_level(ic)
                broad,high = int(c >= 4 and ic >= 4),int(c == 5 and ic == 5)
                if p[4] == 0 and broad:
                    raise ValueError('Zero raw proximity classified as priority: '+g)
                ej_categories[g] = (sl,il,'LMH'[sl-1]+'-'+'LMH'[il-1],broad,high)
                ej_scores[g] = (s/100.0)*p[5]
            prox_log('[PASS] S3.09.02 bivariate and priority classification completed.')

            # S3.09.03 - Supporting score and tie-preserving quantiles
            ej_thresholds = [linear_quantile(ej_scores.values(),q) for q in (0.2,0.4,0.6,0.8)]
            ej_classes = {g:1+sum(v>t for t in ej_thresholds) for g,v in ej_scores.items()}
            if any(not math.isfinite(v) or not 0 <= v <= 1 for v in ej_scores.values()):
                raise ValueError('Combined score range violation.')
            if len(set(ej_thresholds)) != 4:
                arcpy.AddWarning('Duplicate EJ quantile thresholds; ties retained.')
            prox_log(f'EJ score range: {min(ej_scores.values())} to {max(ej_scores.values())}')
            prox_log(f'EJ quantile thresholds: {ej_thresholds}')
            prox_log('[PASS] S3.09.03 combined score completed.')

            # S3.09.04 - Descriptive association on paired valid tracts
            ej_rank_s = percentile_ranks({g:ej_svi[g][0] for g in ej_valid})
            ej_rank_i = percentile_ranks({g:prox_expected[g][5] for g in ej_valid})
            ej_ms = math.fsum(ej_rank_s.values())/len(ej_valid)
            ej_mi = math.fsum(ej_rank_i.values())/len(ej_valid)
            ej_cov = math.fsum((ej_rank_s[g]-ej_ms)*(ej_rank_i[g]-ej_mi) for g in ej_valid)
            ej_den = math.sqrt(math.fsum((v-ej_ms)**2 for v in ej_rank_s.values())*math.fsum((v-ej_mi)**2 for v in ej_rank_i.values()))
            ej_rho = ej_cov/ej_den if ej_den else None
            if ej_rho is not None and not -1.000000000001 <= ej_rho <= 1.000000000001:
                raise ValueError('Spearman correlation range violation.')
            prox_log(f'Spearman rho (paired valid tracts, descriptive): {ej_rho}')
            prox_log('[PASS] S3.09.04 descriptive association completed.')

            # S3.09.05 - Permanent combined table and final spatial output
            ej_schema = [('SVI_SCORE','DOUBLE',None),('SVI_LABEL','TEXT',20),('SVI_LEVEL','SHORT',None),('IPI_LEVEL','SHORT',None),('BIV_CODE','TEXT',3),('EJ_SCORE','DOUBLE',None),('EJ_CLASS','SHORT',None),('BROAD_PRI','SHORT',None),('HIGH_PRI','SHORT',None),('EJ_VALID','SHORT',None)]
            ej_new_fields = [f[0] for f in ej_schema]
            ej_values = {}
            for g,(s,c) in ej_svi.items():
                if g in ej_valid:
                    sl,il,code,broad,high = ej_categories[g]
                    ej_values[g] = (s/100.0,prox_labels[c-1],sl,il,code,ej_scores[g],ej_classes[g],broad,high,1)
                else:
                    ej_values[g] = (None,None,None,ej_level(prox_expected[g][6]),None,None,None,None,None,0)
            ej_table_schema = [prox_schema[0],('SVI','DOUBLE',None),('SVI_CLASS','SHORT',None)] + prox_schema[1:] + ej_schema
            ej_table_fields = [f[0] for f in ej_table_schema]
            ej_table_rows = {g:ej_svi[g]+prox_expected[g]+ej_values[g] for g in ej_svi}
            ej_spatial_schema = prox_schema[1:] + ej_schema
            ej_spatial_fields = [f[0] for f in ej_spatial_schema]
            ej_spatial_rows = {g:prox_expected[g]+ej_values[g] for g in ej_svi}
            ej_table = os.path.join(working_gdb,'Tract_EJ_Table')
            ej_final = os.path.join(working_gdb,'Harris_EJ_Final_2024')
            ej_created = []
            def ej_add_fields(dataset,schema):
                for name,typ,length in schema:
                    kwargs = {'field_is_nullable':'NULLABLE'}
                    if length:
                        kwargs['field_length'] = length
                    add_field_result = arcpy.management.AddField(dataset,name,typ,**kwargs)
            def ej_verify(dataset,schema,fields,expected,spatial=False):
                fm = {f.name.upper():f for f in arcpy.ListFields(dataset)}
                for name,typ,length in schema:
                    if name not in fm or fm[name].type != type_map[typ] or (length and fm[name].length < length):
                        raise ValueError('Combined schema mismatch: '+name)
                seen = set()
                if spatial:
                    verify_svi_output(dataset)
                with arcpy.da.SearchCursor(dataset,['GEOID']+fields) as cursor:
                    for g,*actual in cursor:
                        if g in seen or g not in expected:
                            raise ValueError('Unexpected combined output GEOID: '+str(g))
                        for a,b in zip(actual,expected[g]):
                            if isinstance(b,float):
                                if a is None or not math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-10):
                                    raise ValueError('Combined numeric mismatch: '+g)
                            elif a != b:
                                raise ValueError('Combined attribute mismatch: '+g)
                        seen.add(g)
                if seen != set(expected):
                    raise ValueError('Combined output coverage mismatch.')
            try:
                if not arcpy.Exists(ej_table):
                    ej_created.append(ej_table)
                    create_table_result = arcpy.management.CreateTable(working_gdb,'Tract_EJ_Table')
                    ej_add_fields(ej_table,ej_table_schema)
                    with arcpy.da.InsertCursor(ej_table,ej_table_fields,explicit=True) as cursor:
                        for g,v in sorted(ej_table_rows.items()):
                            cursor.insertRow((g,)+v)
                ej_verify(ej_table,ej_table_schema,ej_table_fields[1:],ej_table_rows)
                prox_log('Tract_EJ_Table action: '+('Created' if ej_table in ej_created else 'Verified existing'))
                if not arcpy.Exists(ej_final):
                    ej_created.append(ej_final)
                    copy_features_result = arcpy.management.CopyFeatures(svi_output,ej_final)
                    ej_add_fields(ej_final,ej_spatial_schema)
                    with arcpy.da.UpdateCursor(ej_final,['GEOID']+ej_spatial_fields,explicit=True) as cursor:
                        for row in cursor:
                            cursor.updateRow((row[0],)+ej_spatial_rows[row[0]])
                ej_verify(ej_final,ej_spatial_schema,ej_spatial_fields,ej_spatial_rows,True)
                prox_log('Harris_EJ_Final_2024 action: '+('Created' if ej_final in ej_created else 'Verified existing'))
                prox_log('[PASS] S3.09.05 combined outputs completed.')

                # S3.09.06 - Final reconciliation and descriptive summaries
                ej_counts = {a+'-'+b:sum(v[2]==a+'-'+b for v in ej_categories.values()) for a in 'LMH' for b in 'LMH'}
                ej_broad = sum(v[3] for v in ej_categories.values())
                ej_high = sum(v[4] for v in ej_categories.values())
                ej_n = len(ej_valid)
                if sum(ej_counts.values()) != ej_n or ej_counts['H-H'] != ej_broad or not 0 <= ej_high <= ej_broad <= ej_n:
                    raise ValueError('Combined priority reconciliation failed.')
                prox_log(f'Final combined records: {len(ej_svi)}')
                prox_log(f'Valid combined tracts: {ej_n}; insufficient data: {len(ej_svi)-ej_n}')
                prox_log(f'Bivariate counts: {ej_counts}')
                prox_log(f'EJ class counts: {[sum(v==c for v in ej_classes.values()) for c in range(1,6)]}')
                prox_log(f'Broad priority: {ej_broad} ({100*ej_broad/ej_n:.4f}%)')
                prox_log(f'Highest priority: {ej_high} ({100*ej_high/ej_n:.4f}%)')
                prox_log(f'Other broad priority: {ej_broad-ej_high}; non-priority: {ej_n-ej_broad}')
                prox_log('[PASS] S3.09.06 Final combined environmental justice quality assurance completed.')
            except Exception:
                for dataset in reversed(ej_created):
                    if arcpy.Exists(dataset):
                        delete_result = arcpy.management.Delete(dataset)
                raise

            # S3.10.01-07 - Automated reporting (TA-01 through TA-06)
            import statistics
            import tempfile
            import struct
            tables_dir = os.path.join(outputs, 'Tables')
            charts_dir = os.path.join(outputs, 'Charts')
            for folder in (tables_dir, charts_dir):
                if not os.path.isdir(folder):
                    raise ValueError('Missing reporting folder: '+folder)
            charts_enabled = bool(parameters[1].value)
            prox_log('S3.10.01 - Reporting environment validated')
            # Use the reconciled in-memory values from S3.04-S3.09.
            total = len(ej_svi)
            def report_stats(name, values):
                vals = [v for v in values if v is not None]
                if not vals or any(not math.isfinite(v) for v in vals):
                    raise ValueError('Invalid reporting values: '+name)
                return [name,len(vals),min(vals),max(vals),statistics.mean(vals),statistics.median(vals)]
            stat_header = ['Metric','N','Minimum','Maximum','Mean','Median']
            indicator_rows = [report_stats(k,[v for v in rates.values()]) for k,rates in indicator_rates.items()]
            priority_rows = [('Highest priority',ej_high),('Other broad priority',ej_broad-ej_high),('Non-priority',ej_n-ej_broad),('Insufficient data',total-ej_n)]
            if sum(n for _,n in priority_rows) != total:
                raise ValueError('Reporting priority totals mismatch')
            missing_rows = [[g,k] for g in sorted(incomplete_geoids) for k,v in combined_indicators[g].items() if v is None]
            if {r[0] for r in missing_rows} != incomplete_geoids:
                raise ValueError('Missing indicator reporting mismatch')
            prox_log('S3.10.02-03 - Reporting extraction and statistics completed')
            qa_rows = [('Census tracts',total),('Complete analytical tracts',ej_n),('Incomplete tracts',total-ej_n),('Duplicate final GEOIDs',0),('TRI reporting records',tri_record_count),('Unique Texas TRI IDs',len(tri_unique_facilities)),('Additional TRI reporting records collapsed',tri_record_count-len(tri_unique_facilities)),('Reported Harris facilities',tri_dedup_harris),('Unique facilities missing FRS ID',tri_dedup_missing_frs),('TRI source datum','Unconfirmed; WGS84 assumed')]
            vulnerability_rows = [('Primary SVI '+k,v) for k,v in zip(stat_header[1:],report_stats('SVI',valid_svi.values())[1:])]
            vulnerability_rows += [('Q'+str(q),v) for q,v in zip((20,40,60,80),svi_thresholds)] + [('Class '+str(c),class_counts[c]) for c in range(1,6)]
            proximity_rows = [report_stats(k,[v[i] for v in prox_expected.values()]) for i,k in enumerate(prox_fields[1:7])]
            proximity_rows += [['IPI Q'+str(q),'','','',v,''] for q,v in zip((20,40,60,80),prox_thresholds)]
            proximity_rows += [['IPI class '+str(c),sum(v[6]==c for v in prox_expected.values()),'','','',''] for c in range(1,6)]
            reports = {
                'T01_Data_QA': (['Metric','Value'],qa_rows),
                'T02_Indicator_Summary': (stat_header,indicator_rows),
                'T03_Vulnerability_Summary': (['Metric','Value'],vulnerability_rows),
                'T04_Proximity_Summary': (stat_header,proximity_rows),
                'T05_Bivariate_Summary': (['Category','Count','Percent_valid'],[(k,n,100*n/ej_n) for k,n in ej_counts.items()]),
                'T06_Priority_Summary': (['Category','Count','Percent_all','Percent_valid'],[(k,n,100*n/total,100*n/ej_n if k!='Insufficient data' else '') for k,n in priority_rows]+[('Broad priority (includes highest)',ej_broad,100*ej_broad/total,100*ej_broad/ej_n)]),
                'T07_Sensitivity_Summary': (['Metric','Value'],list(sensitivity_summary.items())+[('SVI vs IPI Spearman rho',ej_rho)]),
                'T08_Missing_Data': (['GEOID','Missing_indicator'],missing_rows)
            }
            # Stage files before publishing; existing CSVs must match exactly.
            with tempfile.TemporaryDirectory(prefix='EJ_S310_',dir=outputs) as report_tmp:
                pending = []
                for name,(header,rows) in reports.items():
                    dest = os.path.join(tables_dir,name+'.csv')
                    staged = os.path.join(report_tmp,name+'.csv')
                    with open(staged,'w',newline='',encoding='utf-8-sig') as stream:
                        writer = csv.writer(stream)
                        writer.writerow(header)
                        writer.writerows(rows)
                    with open(staged,newline='',encoding='utf-8-sig') as stream:
                        actual = list(csv.reader(stream))
                    expected = [[str(x) if x is not None else '' for x in row] for row in [header]+list(rows)]
                    if actual != expected:
                        raise ValueError('CSV round-trip mismatch: '+name)
                    if os.path.exists(dest):
                        with open(dest,newline='',encoding='utf-8-sig') as stream:
                            if list(csv.reader(stream)) != expected:
                                raise ValueError('Existing report differs; back up before replacing: '+dest)
                        prox_log(name+': Verified existing')
                    else:
                        pending.append((staged,dest))
                for staged,dest in pending:
                    os.rename(staged,dest)
                    prox_log(os.path.basename(dest)+': Created')
                prox_log('[PASS] S3.10.04 - Eight CSV reports validated')
                if charts_enabled:
                    # ArcPy chart sources are temporary geodatabase tables, not analytical outputs.
                    chart_gdb = arcpy.management.CreateFileGDB(report_tmp,'Charts.gdb').getOutput(0)
                    def chart_source(name,fields,rows):
                        path = arcpy.management.CreateTable(chart_gdb,name).getOutput(0)
                        for field,kind in fields:
                            add_field_result = arcpy.management.AddField(path,field,kind)
                        with arcpy.da.InsertCursor(path,[f for f,t in fields]) as cur:
                            for row in rows:
                                cur.insertRow(row)
                        if int(arcpy.management.GetCount(path).getOutput(0)) != len(rows):
                            raise ValueError('Chart source count mismatch: '+name)
                        return path
                    def chart_export(name,title,kind,fields,rows,x,y,xtitle,ytitle):
                        source = chart_source(name,fields,rows)
                        chart = arcpy.Chart(name)
                        chart.type = kind
                        chart.title = title
                        chart.dataSource = source
                        if x:
                            chart.xAxis.field = x
                        chart.yAxis.field = y
                        chart.xAxis.title = xtitle
                        chart.yAxis.title = ytitle
                        staged = os.path.join(report_tmp,name+'.png')
                        chart.exportToPNG(staged,width=1600,height=1000)
                        def png_check(path):
                            with open(path,'rb') as stream:
                                header = stream.read(24)
                            if len(header)!=24 or header[:8]!=b'\x89PNG\r\n\x1a\n' or header[12:16]!=b'IHDR' or min(struct.unpack('>II',header[16:24]))<=0:
                                raise ValueError('Invalid PNG: '+path)
                        png_check(staged)
                        dest = os.path.join(charts_dir,name+'.png')
                        # Regenerate on rerun; never accept a stale image merely because it exists.
                        existed = os.path.exists(dest)
                        os.replace(staged,dest)
                        png_check(dest)
                        prox_log(name+(': Regenerated' if existed else ': Created'))
                        del chart
                    try:
                        rate_fields = [('POV_RATE','DOUBLE'),('EDU_RATE','DOUBLE'),('LANG_RATE','DOUBLE'),('RENT_RATE','DOUBLE')]
                        chart_export('C01_Indicator_Boxplots','Socioeconomic indicators (complete cases)','boxPlot',rate_fields,[reference_population[g] for g in sorted(reference_population)],None,[f for f,t in rate_fields],'Indicator','Percent')
                        chart_export('C02_SVI_IPI','SVI vs IPI (paired valid tracts)','scatter',[('SVI','DOUBLE'),('IPI','DOUBLE')],[(ej_svi[g][0]/100,prox_expected[g][5]) for g in sorted(ej_valid)],'SVI','IPI','SVI (0–1)','IPI (0–1)')
                        chart_export('C03_Bivariate','Bivariate category counts','bar',[('Category','TEXT'),('Tracts','LONG')],list(ej_counts.items()),'Category','Tracts','SVI–IPI category','Tracts')
                        chart_export('C04_Priority','Priority distribution (all tracts)','bar',[('Category','TEXT'),('Tracts','LONG')],priority_rows,'Category','Tracts','Priority category','Tracts')
                        chart_export('C05_Sensitivity','Normalization sensitivity: vulnerability class counts','bar',[('ClassLabel','TEXT'),('Percentile','LONG'),('MinMax','LONG')],[(prox_labels[c-1],class_counts[c],sum(v==c for v in minmax_classes.values())) for c in range(1,6)],'ClassLabel',['Percentile','MinMax'],'Vulnerability class','Tracts')
                    finally:
                        clear_workspace_cache_result = arcpy.management.ClearWorkspaceCache(chart_gdb)
                    prox_log('[PASS] S3.10.05 - Five chart PNG exports completed')
                else:
                    prox_log('S3.10.05 - Charts skipped by Export Charts parameter')
            prox_log('[PASS] S3.10.06-07 - Reporting output QA completed; rerun supported')

        except arcpy.ExecuteError:
            error_details = arcpy.GetMessages(2)
            if logger is not None and file_handler is not None:
                logger.exception("ArcPy execution failed: %s", error_details)
            arcpy.AddError(error_details or "ArcPy execution failed.")
            raise

        except Exception as exc:
            if logger is not None and file_handler is not None:
                logger.exception("Project execution failed: %s", exc)
            arcpy.AddError("Project execution failed: " + str(exc))
            raise

        finally:
            try:
                arcpy.env.overwriteOutput = previous_overwrite
                arcpy.AddMessage("Original overwrite setting restored.")
                if logger is not None and file_handler is not None:
                    logger.info("Original overwrite setting restored.")
            finally:
                if file_handler is not None:
                    try:
                        if logger is not None:
                            logger.removeHandler(file_handler)
                    finally:
                        file_handler.close()
                arcpy.AddMessage("Execution cleanup completed.")

        return


    def postExecute(self, parameters):
        """This method takes place after outputs are processed and
        added to the display."""
        return
