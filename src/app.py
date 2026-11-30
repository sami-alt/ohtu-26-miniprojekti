import re

from flask import Response, abort, flash, jsonify, redirect, render_template, request, url_for
from sqlalchemy.exc import DBAPIError

from config import app, test_env
from db_helper import reset_db, seed_db
from entities.reference import references_to_bibtex
from repositories.reference_repository import (
    count_references,
    create_reference,
    delete_reference,
    get_references,
    get_references_matching,
    update_reference,
)
from repositories.reference_type_repository import (
    get_reference_type,
    get_reference_types
)
from repositories.tag_repository import (
    add_tag_to_reference,
    delete_tag_from_reference as delete_tag_record,
)
from search import filled_filters, filters_from_args, filters_to_args

CITATION_KEY_REGEX = r"[\w\-]+"

SOURCE_TYPES = {
    "book": {
        "label": "Book",
        "title": "Add a book",
        "page_title": "Add book",
        "action": "/create_source/book",
        "submit_label": "Add book",
        "fields": [
            {
                "name": "author",
                "label": "Author",
                "type": "text",
                "required": True,
            },
            {
                "name": "title",
                "label": "Title",
                "type": "text",
                "required": True,
            },
            {
                "name": "publisher",
                "label": "Publisher",
                "type": "text",
                "required": True,
            },
            {
                "name": "year",
                "label": "Year",
                "type": "number",
                "required": True,
            },
        ],
    },
    "article": {
        "label": "Journal article",
        "title": "Add a journal article",
        "page_title": "Add a journal article",
        "action": "/create_source/article",
        "submit_label": "Add article",
        "fields": [
            {
                "name": "author",
                "label": "Author",
                "type": "text",
                "required": True,
            },
            {
                "name": "title",
                "label": "Title",
                "type": "text",
                "required": True,
            },
            {
                "name": "journal",
                "label": "Journal",
                "type": "text",
                "required": True,
            },
            {
                "name": "year",
                "label": "Year",
                "type": "number",
                "required": True,
            },
            {
                "name": "volume",
                "label": "Volume",
                "type": "text",
                "required": False,
            },
            {
                "name": "number",
                "label": "Number",
                "type": "text",
                "required": False,
            },
            {
                "name": "pages",
                "label": "Pages",
                "type": "text",
                "required": False,
            },
        ],
    },
    "inproceedings": {
        "label": "Conference paper",
        "title": "Add a conference paper",
        "page_title": "Add a conference paper",
        "action": "/create_source/inproceedings",
        "submit_label": "Add a conference paper",
        "fields": [
            {
                "name": "author",
                "label": "Author",
                "type": "text",
                "required": True,
            },
            {
                "name": "title",
                "label": "Title",
                "type": "text",
                "required": True,
            },
            {
                "name": "booktitle",
                "label": "Conference proceedings title",
                "type": "text",
                "required": True,
            },
            {
                "name": "year",
                "label": "Year",
                "type": "number",
                "required": True,
            },
            {
                "name": "pages",
                "label": "Pages",
                "type": "text",
                "required": False,
            },
        ],
    },
}

SEARCH_FIELDS = [
    "author",
    "title",
    "publisher",
    "year",
    "journal",
    "volume",
    "number",
    "pages",
    "booktitle",
    "type",
]


def _render_source_form(source_type_name=""):
    source_type = get_reference_type(source_type_name)
    return render_template(
        "new_source.html",
        source_type=source_type,
        source_types=get_reference_types(),
        CITATION_KEY_REGEX=CITATION_KEY_REGEX
    )


def _render_modify_source_form(source_type=None, citation_key=None, reference=None):
    source = SOURCE_TYPES.get(source_type)
    return render_template(
        "modify_source.html",
        source=source,
        source_type=source_type,
        source_types=SOURCE_TYPES,
        page_title=source["page_title"] if source else "Add source",
        citation_key=citation_key,
        reference=reference,
    )


@app.route("/")
def index():
    if request.args.get("action") == "clear":
        return redirect("/")

    filters = [
        {"field": field, "value": value}
        for field, value in filters_from_args(request.args)
    ]
    if request.args.get("action") == "add":
        filters.append({"field": "author", "value": ""})
    if not filters:
        filters.append({"field": "author", "value": ""})

    active_filters = [
        (item["field"], item["value"])
        for item in filters
        if item["field"].strip() and item["value"].strip()
    ]
    references = get_references_matching(active_filters)
    has_sources = bool(references) or bool(get_references())
    return render_template(
        "index.html",
        references=references,
        filters=filters,
        search_fields=SEARCH_FIELDS,
        no_matching_sources=bool(active_filters) and has_sources and not references,
        export_url=url_for("export_bibtex", **filters_to_args(active_filters)),
    )


@app.route("/api/references", methods=["GET"])
def search_references():
    filters = [
        (field, value)
        for field, values in request.args.lists()
        if field not in ("field", "value")
        for value in values
    ]
    filters.extend(filters_from_args(request.args))
    references = get_references_matching(filters)
    return jsonify({
        "references": [
            {
                "type": reference.type,
                "citation_key": reference.citation_key,
                "fields": reference.fields,
            }
            for reference in references
        ],
    })


@app.route("/new_source", methods=["GET"])
def choose_source_type():
    source_type = request.args.get("type")
    if source_type and source_type not in SOURCE_TYPES:
        abort(404)
    return _render_source_form(source_type)


@app.route("/create_source/<source_type>", methods=["POST"])
def create_source(source_type: str):
    ref_type = get_reference_type(source_type)
    if not ref_type:
        abort(404)

    citation_key = request.form.get("citation_key")
    if not citation_key \
    or not re.fullmatch(CITATION_KEY_REGEX, citation_key):
        abort(400)

    field_names = ref_type.required_fields + ref_type.optional_fields
    fields = {}
    for field_name in field_names:
        value = request.form.get(field_name)
        if value:
            fields[field_name] = value

    try:
        create_reference(source_type, citation_key, fields)
    except DBAPIError:
        flash("An entry with this citation key already exists!")
        return redirect("/new_source")

    flash(f"{ref_type.get_display_name().capitalize()} added successfully.", "success")
    return redirect("/")


@app.route("/new_<source_type>")
def new_anything(source_type: str):
    return redirect(f"/new_source?type={source_type}")


@app.route("/modify_reference_by_citation_key/<citation_key>", methods=["POST"])
def modify_reference(citation_key):
    references = get_references()
    reference_by_citation_key = next(
        (ref for ref in references if ref.citation_key == citation_key),
        None,
    )
    if reference_by_citation_key is None:
        flash(f"No reference found with citation key: {citation_key}")
        return redirect("/")

    return _render_modify_source_form(
        source_type=reference_by_citation_key.type,
        citation_key=citation_key,
        reference=reference_by_citation_key,
    )


@app.route(
    "/modify_reference/<citation_key>",
    methods=["POST"],
)
def modify_reference_by_citation_key(citation_key):
    try:
        references = get_references()
        existing = next(
            (ref for ref in references if ref.citation_key == citation_key),
            None,
        )
        if existing is None:
            raise ValueError(f"No reference found with citation key: {citation_key}")

        source = SOURCE_TYPES.get(existing.type)
        if source is None:
            raise ValueError(f"Unknown reference type: {existing.type}")

        fields = {}
        for field in source["fields"]:
            value = request.form.get(field["name"], "").strip()
            if field["required"] and not value:
                raise ValueError(f"{field['label']} is required.")
            fields[field["name"]] = value

        if "year" in fields:
            int(fields["year"])

        update_reference(citation_key, fields)
        return redirect("/")
    except Exception as error:  # pylint: disable=broad-exception-caught
        flash(str(error))
        return redirect("/")


@app.route(
    "/delete_reference_by_citation_key/<citation_key>",
    methods=["POST"],
)
def delete_reference_by_citation_key(citation_key):
    try:
        delete_reference(citation_key)
        return redirect("/")
    except Exception as error:  # pylint: disable=broad-exception-caught
        flash(str(error))
        return redirect("/")


@app.route("/seed")
def seed_database():
    seed_db()
    return redirect("/")

@app.route("/add_tag_to_reference/<citation_key>", methods=["POST"])
def add_tag_to_reference_by_citation(citation_key):
    try:
        tag = request.form.get("tag", "").strip()
        if not tag:
            flash("Tag cannot be empty.")
            return redirect("/")

        add_tag_to_reference(citation_key, tag)
        flash(f"Tag '{tag}' added to reference with citation key: {citation_key}", "success")
        return redirect("/")
    except Exception as error:  # pylint: disable=broad-exception-caught
        flash(str(error))
        return redirect("/")

@app.route("/delete_tag_from_reference/<citation_key>", methods=["POST"])
def delete_tag_from_reference(citation_key):
    tag_name = request.form.get("tag_name", "")
    if not tag_name:
        flash("Tag name is required.")
        return redirect("/")

    try:
        delete_tag_record(citation_key, tag_name)
        flash(
            f"Tag '{tag_name}' deleted from reference with citation key: "
            f"{citation_key}",
            "success",
        )
        return redirect("/")
    except Exception as error:  # pylint: disable=broad-exception-caught
        flash(str(error))
        return redirect("/")

@app.route("/export")
def export_bibtex():
    filters = filled_filters(filters_from_args(request.args))
    references = get_references_matching(filters)
    if not references:
        flash("No sources to export.")
        return redirect(url_for("index", **filters_to_args(filters)))
    return render_template(
        "export.html",
        bibtex=references_to_bibtex(references),
        download_url=url_for("download_bibtex", **filters_to_args(filters)),
        filters=filters,
        exported_count=len(references),
        total_count=count_references(),
    )


@app.route("/export/download")
def download_bibtex():
    filters = filters_from_args(request.args)
    references = get_references_matching(filters)
    if not references:
        flash("No sources to export.")
        return redirect(url_for("index", **filters_to_args(filters)))
    return Response(
        references_to_bibtex(references),
        mimetype="application/x-bibtex",
        headers={"Content-Disposition": "attachment; filename=references.bib"}
    )


# testausta varten oleva reitti
if test_env:

    @app.route("/reset_db")
    def reset_database():
        reset_db()
        return jsonify({"message": "db reset"})
