import re

from flask import Response, abort, flash, jsonify, redirect, render_template, request, url_for
import requests
from sqlalchemy.exc import DBAPIError

from config import app, test_env
from db_helper import reset_db, seed_demo_db, seed_large_test_db
from entities.reference import Reference
from entities.reference import references_to_bibtex
from repositories.reference_repository import (
    REFERENCES_PER_PAGE,
    count_references,
    create_reference,
    delete_reference,
    get_references,
    get_reference,
    get_references_matching,
    get_references_paginated,
    update_reference,
)
from repositories.reference_type_repository import (
    get_reference_type,
    get_reference_types
)
from repositories.tag_repository import (
    add_tag_to_reference,
    delete_tag_from_reference as delete_tag_record,
    get_tag_counts,
)
from search import parse_query, search_fields, tag_filter, toggle_tag_filter

from bibtex import BibtexError, parse_entry

CITATION_KEY_REGEX = r"[\w\-]+"


def _search_from_request():
    query = request.args.get("q", "").strip()
    return parse_query(query), ({"q": query} if query else {})


def _render_source_form(source_type_name=None):
    source_type = get_reference_type(source_type_name or "")
    return render_template(
        "new_source.html",
        source_type=source_type,
        source_types=get_reference_types(),
        CITATION_KEY_REGEX=CITATION_KEY_REGEX,
        prefilled_fields={}
    )


def _render_modify_source_form(reference: Reference):
    reference_type = get_reference_type(reference.type)
    return render_template(
        "modify_source.html",
        reference=reference,
        reference_type=reference_type
    )


def _tag_filter_urls(query: str, references: list[Reference]) -> dict[str, str]:
    return {
        tag: url_for("index", q=toggle_tag_filter(query, tag) or None)
        for reference in references
        for tag in reference.tags
    }


@app.route("/")
def index():
    search, search_args = _search_from_request()
    query = request.args.get("q", "").strip()
    page_number = request.args.get("page", "1")
    try:
        page = int(page_number)
        if page < 1:
            raise ValueError
    except ValueError:
        flash("Invalid page number.")
        return redirect(url_for("index", q=query or None))

    database_count = count_references()
    if search.is_empty():
        total_count = database_count
        all_references = None
    else:
        all_references = sorted(
            get_references_matching(search),
            key=lambda reference: reference.citation_key,
        )
        total_count = len(all_references)

    total_pages = max(1, (total_count + REFERENCES_PER_PAGE - 1) // REFERENCES_PER_PAGE)
    page = min(page, total_pages)
    offset = (page - 1) * REFERENCES_PER_PAGE
    if all_references is None:
        references = get_references_paginated(offset=offset)
    else:
        references = all_references[offset:offset + REFERENCES_PER_PAGE]

    has_sources = database_count > 0
    return render_template(
        "index.html",
        references=references,
        query=query,
        search=search,
        tag_filter_urls=_tag_filter_urls(query, references),
        search_fields=search_fields(),
        search_tags=[(tag, tag_filter(tag), uses) for tag, uses in get_tag_counts()],
        no_matching_sources=not search.is_empty() and has_sources and not references,
        export_url=url_for("export_bibtex", **search_args),
        previous_page_url=(
            url_for("index", **search_args, page=page - 1) if page > 1 else None
        ),
        next_page_url=(
            url_for("index", **search_args, page=page + 1)
            if page < total_pages else None
        ),
        current_page=page,
        total_pages=total_pages,
        offset=offset,
    )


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

@app.route("/seed_large")
def seed_large_database():
    seed_large_test_db()
    return redirect("/")

@app.route("/seed_demo")
def seed_demo_database():
    seed_demo_db()
    return redirect("/")

@app.route("/add_tag_to_reference/<citation_key>", methods=["POST"])
def add_tag_to_reference_by_citation(citation_key):
    try:
        tag = request.form.get("tag", "").strip()
        if not tag:
            flash("Tag cannot be empty.")
            return redirect("/")
        if '"' in tag:
            flash("Tag cannot contain quotation marks.")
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
    search, search_args = _search_from_request()
    query = request.args.get("q", "").strip()
    references = get_references_matching(search)
    if not references:
        flash("No sources to export.")
        return redirect(url_for("index", **search_args))
    return render_template(
        "export.html",
        bibtex=references_to_bibtex(references),
        download_url=url_for("download_bibtex", **search_args),
        query=query,
        search=search,
        exported_count=len(references),
        total_count=count_references(),
    )


@app.route("/export/download")
def download_bibtex():
    search, search_args = _search_from_request()
    references = get_references_matching(search)
    if not references:
        flash("No sources to export.")
        return redirect(url_for("index", **search_args))
    return Response(
        references_to_bibtex(references),
        mimetype="application/x-bibtex",
        headers={"Content-Disposition": "attachment; filename=references.bib"}
    )

#test doi 10.1007/978-0-387-69002-5
@app.route("/import_doi", methods=["POST"])
def import_doi():
    doi = request.form.get("doi", "").strip()
    if not doi:
        flash("DOI cannot be empty.")
        return redirect("/")
    try:
        url = f"https://doi.org/{doi}"
        headers = {"Accept": "application/x-bibtex"}
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code != 200:
            flash(f"Failed to fetch BibTeX for DOI {doi}. Status code: {response.status_code}")
            return redirect("/")
        ref_bibtex = response.text
        print(f"Fetched BibTeX for DOI {doi}: {ref_bibtex}")
    except requests.RequestException as error:
        flash(str(error))
        return redirect("/")

    try:
        reference = parse_entry(ref_bibtex)
    except BibtexError as error:
        print(f"Error parsing reference: {error}")
        flash(f"Error parsing reference: {error}")
        return redirect("/")
    print(f"Parsed reference: {reference}")
    flash("DOI imported successfully.", "success")

    source_type = get_reference_type(reference.type)
    return render_template(
        "new_source.html",
        source_type=source_type,
        source_types=get_reference_types(),
        CITATION_KEY_REGEX=CITATION_KEY_REGEX,
        prefilled_fields=reference.fields
    )

@app.route("/next_page/<page_number>")
def next_page(page_number):
    try:
        page = int(page_number)
        if page < 1:
            raise ValueError
    except ValueError:
        flash("Invalid page number.")
        return redirect(url_for("index"))
    return redirect(url_for(
        "index", page=page, q=request.args.get("q", "").strip() or None
    ))

@app.route("/previous_page/<page_number>")
def previous_page(page_number):
    try:
        page = int(page_number)
        if page < 2:
            raise ValueError
    except ValueError:
        flash("Invalid page number.")
        return redirect(url_for("index"))
    return redirect(url_for(
        "index", page=page - 1, q=request.args.get("q", "").strip() or None
    ))

# testausta varten oleva reitti
if test_env:

    @app.route("/reset_db")
    def reset_database():
        reset_db()
        return jsonify({"message": "db reset"})
