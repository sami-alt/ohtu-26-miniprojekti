import uuid

from flask import abort, flash, jsonify, redirect, render_template, request
from sqlalchemy.exc import DBAPIError

from config import app, test_env
from db_helper import reset_db, seed_db
from entities.reference import Reference
from repositories.reference_repository import (
    create_reference,
    delete_reference,
    get_references,
    get_reference,
    get_references_matching,
    update_reference,
)
from repositories.reference_type_repository import (
    get_reference_type,
    get_reference_types
)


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


def _render_source_form(source_type_name=None):
    source_type = get_reference_type(source_type_name or "")
    return render_template(
        "new_source.html",
        source_type=source_type,
        source_types=get_reference_types()
    )


def _render_modify_source_form(reference: Reference):
    reference_type = get_reference_type(reference.type)
    return render_template(
        "modify_source.html",
        reference=reference,
        reference_type=reference_type
    )


@app.route("/")
def index():
    if request.args.get("action") == "clear":
        return redirect("/")

    filters = [
        {"field": field, "value": value}
        for field, value in zip(
            request.args.getlist("field"),
            request.args.getlist("value"),
        )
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
    )


@app.route("/api/references", methods=["GET"])
def search_references():
    filters = [
        (field, value)
        for field, values in request.args.lists()
        if field not in ("field", "value")
        for value in values
    ]
    filters.extend(zip(
        request.args.getlist("field"),
        request.args.getlist("value"),
    ))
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
    if source_type and source_type not in map(lambda r: r.name, get_reference_types()):
        abort(404)
    return _render_source_form(source_type)


@app.route("/create_source/<source_type>", methods=["POST"])
def create_source(source_type: str):
    ref_type = get_reference_type(source_type)
    if not ref_type:
        abort(404)

    field_names = ref_type.required_fields + ref_type.optional_fields
    fields =  {}
    for field_name in field_names:
        value = request.form.get(field_name)
        if value:
            fields[field_name] = value

    try:
        create_reference(source_type, str(uuid.uuid4()), fields)
    except DBAPIError as err:
        flash(str(err))
        return redirect("/create_source")

    flash(f"{ref_type.get_display_name().capitalize()} added successfully.", "success")
    return redirect("/")


@app.route("/new_<source_type>")
def new_anything(source_type: str):
    return redirect(f"/new_source?type={source_type}")


@app.route("/modify_reference_by_citation_key/<citation_key>", methods=["POST"])
def modify_reference(citation_key):
    reference = get_reference(citation_key)
    if reference is None:
        flash(f"No reference found with citation key: {citation_key}")
        return redirect("/")

    return _render_modify_source_form(reference)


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

        reference_type = get_reference_type(existing.type)
        if reference_type is None:
            raise ValueError(f"Unknown reference type: {existing.type}")

        fields = {}
        for name in reference_type.fields:
            value = request.form.get(name, "").strip()
            fields[name] = value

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


# testausta varten oleva reitti
if test_env:

    @app.route("/reset_db")
    def reset_database():
        reset_db()
        return jsonify({"message": "db reset"})
