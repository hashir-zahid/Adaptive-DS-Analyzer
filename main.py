import os
import shutil
import zipfile
import uvicorn
from datetime import datetime
from urllib.parse import quote
from bson import ObjectId
from fastapi import FastAPI, Request, Form, File, UploadFile, Query, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from database import projects_collection, versions_collection
from engine.parser import CodeAnalyzer
from engine.decision_engine import DSRecommendationEngine
from engine.battle_arena import DataStructureBattleArena
from engine.diff_engine import VersionDiffEngine

app = FastAPI(title="Adaptive Data Structure Analyzer")

UPLOAD_DIR = "./uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

templates = Jinja2Templates(directory="templates")


def get_source_files(project_id: str, version_number: int):
    version_dir = os.path.abspath(os.path.join(UPLOAD_DIR, f"p{project_id}_v{version_number}"))
    source_extensions = {".py", ".java", ".cpp", ".hpp", ".c", ".h", ".js", ".ts"}
    source_files = []

    if not os.path.isdir(version_dir):
        return source_files

    for root, _, filenames in os.walk(version_dir):
        for filename in filenames:
            if os.path.splitext(filename)[1].lower() not in source_extensions:
                continue
            file_path = os.path.join(root, filename)
            relative_path = os.path.relpath(file_path, version_dir).replace(os.sep, "/")
            source_files.append({
                "path": relative_path,
                "url_path": quote(relative_path, safe=""),
            })

    return sorted(source_files, key=lambda item: item["path"].lower())


def refresh_version_analysis(project_id: str, version):
    analyzer = CodeAnalyzer(os.path.join(UPLOAD_DIR, f"p{project_id}_v{version['version_number']}"))
    ops_count, detected_ds, language = analyzer.analyze()
    workload_profile, recommendations = DSRecommendationEngine(ops_count).evaluate_recommendations()
    update = {
        "detected_language": language,
        "detected_ops": ops_count,
        "current_ds": detected_ds,
        "workload_profile": workload_profile,
        "recommendations": recommendations,
    }
    versions_collection.update_one({"_id": version["_id"]}, {"$set": update})
    version.update(update)
    return version


def get_file_recommendations(project_id: str, version_number: int, language: str):
    version_dir = os.path.abspath(os.path.join(UPLOAD_DIR, f"p{project_id}_v{version_number}"))
    analyzer = CodeAnalyzer(version_dir)
    analyzer.analyze()
    file_recommendations = []
    for file_info in analyzer.file_analysis:
        _, recommendations = DSRecommendationEngine(file_info["operations"]).evaluate_recommendations()
        primary = next(iter(recommendations.values()), {})
        file_recommendations.append({
            "path": file_info["path"],
            "current_ds": file_info["data_structures"],
            "recommended": primary.get("recommended", "No recommendation"),
            "recommendations": [{
                "category": category,
                "recommended": recommendation.get("recommended", "Dynamic Array / Vector"),
                "generated_code": generate_recommended_code(
                    language,
                    recommendation.get("recommended", "Dynamic Array / Vector"),
                    file_info["path"],
                ),
            } for category, recommendation in recommendations.items()],
        })
    return file_recommendations


def get_file_recommendation(project_id: str, version_number: int, path: str):
    file_recommendations = get_file_recommendations(project_id, version_number, "")
    return next((item for item in file_recommendations if item["path"] == path), None)


def generate_recommended_code(language: str, recommended: str, file_name: str = "generated_code"):
    generated_header = f"# Generated replacement for {file_name}\n# Recommended data structure: {recommended}\n\n"
    if "Hash" in recommended or "Dictionary" in recommended or "Map" in recommended:
        if language == "C++":
            return f"// Generated replacement for {file_name}\n// Recommended data structure: {recommended}\n\n" + '''#include <string>
#include <unordered_map>

struct Order {
    int id;
    std::string status;
};

class OrderStore {
public:
    void add(int id, const std::string& status) {
        orders[id] = {id, status};
    }

    bool updateStatus(int id, const std::string& status) {
        auto order = orders.find(id);
        if (order == orders.end()) return false;
        order->second.status = status;
        return true;
    }

private:
    std::unordered_map<int, Order> orders;
};'''
    return generated_header + '''class OrderStore:
    """Generated replacement using a hash table for key-based access."""

    def __init__(self):
        self.orders = {}

    def add(self, order):
        self.orders[order["id"]] = order

    def update_status(self, order_id, status):
        order = self.orders.get(order_id)
        if order is None:
            return False
        order["status"] = status
        return True

    def get(self, order_id):
        return self.orders.get(order_id)'''

    if "Heap" in recommended:
        return generated_header + '''import heapq

class PriorityStore:
    """Generated replacement using a binary heap for priority processing."""

    def __init__(self):
        self.items = []

    def add(self, priority, item):
        heapq.heappush(self.items, (-priority, item))

    def pop_highest_priority(self):
        return heapq.heappop(self.items)[1] if self.items else None'''

    if "Tree" in recommended or "B-Tree" in recommended:
        return generated_header + '''from bisect import bisect_left, insort

class OrderedStore:
    """Generated ordered store for sorted access and range queries."""

    def __init__(self):
        self.items = []

    def add(self, item):
        insort(self.items, item)

    def between(self, start, end):
        first = bisect_left(self.items, start)
        last = bisect_left(self.items, end)
        return self.items[first:last]'''

    return generated_header + '''class DynamicStore:
    """Generated replacement using a dynamic array."""

    def __init__(self):
        self.items = []

    def add(self, item):
        self.items.append(item)

    def update(self, index, item):
        self.items[index] = item'''


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    # Fetch all projects from MongoDB
    projects = list(projects_collection.find().sort("created_at", -1))
    for p in projects:
        p["_id"] = str(p["_id"])
        project_versions = list(versions_collection.find({"project_id": p["_id"]}).sort("version_number", -1))
        latest_version = project_versions[0] if project_versions else None
        p["versions"] = project_versions
        p["language"] = latest_version.get("detected_language", "Unknown") if latest_version else "Unknown"
        latest_recommendation = next(iter(latest_version.get("recommendations", {}).values()), {}) if latest_version else {}
        p["latest_recommendation"] = latest_recommendation.get("recommended")
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={"projects": projects},
    )


@app.post("/project/create")
async def create_project(
    name: str = Form(...),
    description: str = Form(""),
    file: UploadFile = File(...)
):
    # Create Project Document in Mongo
    project_doc = {
        "name": name,
        "description": description,
        "created_at": datetime.utcnow()
    }
    result = projects_collection.insert_one(project_doc)
    project_id = str(result.inserted_id)

    await process_version_upload(project_id, file, version_num=1)
    return RedirectResponse(url=f"/project/{project_id}", status_code=status.HTTP_303_SEE_OTHER)


@app.post("/project/{project_id}/upload")
async def upload_new_version(project_id: str, file: UploadFile = File(...)):
    existing_versions_count = versions_collection.count_documents({"project_id": project_id})
    next_ver = existing_versions_count + 1

    await process_version_upload(project_id, file, version_num=next_ver)
    return RedirectResponse(url=f"/project/{project_id}", status_code=status.HTTP_303_SEE_OTHER)


@app.get("/project/{project_id}/version/{version_number}", response_class=HTMLResponse)
async def version_detail(project_id: str, version_number: int, request: Request):
    project = projects_collection.find_one({"_id": ObjectId(project_id)})
    versions = list(versions_collection.find({"project_id": project_id}).sort("version_number", -1))

    if not project or not versions:
        return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)

    selected_version = next(
        (version for version in versions if version["version_number"] == version_number),
        None,
    )
    if not selected_version:
        return RedirectResponse(url=f"/project/{project_id}", status_code=status.HTTP_303_SEE_OTHER)

    selected_version = refresh_version_analysis(project_id, selected_version)
    project["_id"] = str(project["_id"])
    for version in versions:
        version["_id"] = str(version["_id"])

    source_files = get_source_files(project_id, version_number)
    file_recommendations = get_file_recommendations(project_id, version_number, selected_version.get("detected_language", "Unknown"))
    recommendation = next(iter(selected_version.get("recommendations", {}).values()), {})
    recommended = recommendation.get("recommended", "Dynamic Array / Vector")
    return templates.TemplateResponse(
        request=request,
        name="project_detail.html",
        context={"project": project, "versions": versions, "latest": selected_version, "source_files": source_files, "file_recommendations": file_recommendations, "recommended": recommended, "generated_code": generate_recommended_code(selected_version.get("detected_language", "Python"), recommended)},
    )


@app.get("/project/{project_id}/version/{version_number}/file/generated", response_class=HTMLResponse)
async def generated_file_code(project_id: str, version_number: int, request: Request, path: str = Query(...)):
    project = projects_collection.find_one({"_id": ObjectId(project_id)})
    version = versions_collection.find_one({
        "project_id": project_id,
        "version_number": version_number,
    })
    file_info = get_file_recommendation(project_id, version_number, path) if version else None
    if not project or not version or not file_info:
        return RedirectResponse(url=f"/project/{project_id}/version/{version_number}", status_code=status.HTTP_303_SEE_OTHER)

    project["_id"] = str(project["_id"])
    version["_id"] = str(version["_id"])
    return templates.TemplateResponse(
        request=request,
        name="generated_file_code.html",
        context={
            "project": project,
            "version": version,
            "file_info": file_info,
            "generated_code": generate_recommended_code(version.get("detected_language", "Python"), file_info["recommended"]),
        },
    )


@app.post("/project/{project_id}/delete")
async def delete_project(project_id: str):
    projects_collection.delete_one({"_id": ObjectId(project_id)})
    versions_collection.delete_many({"project_id": project_id})

    project_prefix = f"p{project_id}_v"
    for entry in os.listdir(UPLOAD_DIR):
        if entry.startswith(project_prefix):
            entry_path = os.path.join(UPLOAD_DIR, entry)
            if os.path.isdir(entry_path):
                shutil.rmtree(entry_path)

    return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)


async def process_version_upload(project_id: str, file: UploadFile, version_num: int):
    project_dir = os.path.join(UPLOAD_DIR, f"p{project_id}_v{version_num}")
    zip_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(zip_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(project_dir)
    os.remove(zip_path)

    # 1. AST Analysis
    analyzer = CodeAnalyzer(project_dir)
    ops_count, detected_ds, lang = analyzer.analyze()

    # 2. Decision Engine
    engine = DSRecommendationEngine(ops_count)
    workload_profile, recs = engine.evaluate_recommendations()

    # 3. Battle Arena Simulation
    arena = DataStructureBattleArena(element_count=10000)
    battle_results = arena.run_battle(workload_profile)

    # 4. Version Diff Check
    is_significant = False
    if version_num > 1:
        prev_version = versions_collection.find_one({
            "project_id": project_id,
            "version_number": version_num - 1
        })
        if prev_version:
            prev_wp = prev_version.get("workload_profile", {})
            is_significant, _ = VersionDiffEngine.compare_versions(prev_wp, workload_profile)

    # 5. Persist Version Document into Mongo
    version_doc = {
        "project_id": project_id,
        "version_number": version_num,
        "filename": file.filename,
        "detected_language": lang,
        "detected_ops": ops_count,
        "workload_profile": workload_profile,
        "current_ds": detected_ds,
        "battle_results": battle_results,
        "recommendations": recs,
        "is_significant_change": is_significant,
        "created_at": datetime.utcnow()
    }
    versions_collection.insert_one(version_doc)


@app.get("/project/{project_id}", response_class=HTMLResponse)
async def project_detail(project_id: str, request: Request):
    project = projects_collection.find_one({"_id": ObjectId(project_id)})
    if project:
        project["_id"] = str(project["_id"])

    versions = list(versions_collection.find({"project_id": project_id}).sort("version_number", -1))
    for v in versions:
        v["_id"] = str(v["_id"])

    latest = versions[0] if versions else None
    if latest:
        latest = refresh_version_analysis(project_id, latest)
        versions[0] = latest
    source_files = get_source_files(project_id, latest["version_number"]) if latest else []
    file_recommendations = get_file_recommendations(project_id, latest["version_number"], latest.get("detected_language", "Unknown")) if latest else []
    recommendation = next(iter(latest.get("recommendations", {}).values()), {}) if latest else {}
    recommended = recommendation.get("recommended", "Dynamic Array / Vector")

    return templates.TemplateResponse(
        request=request,
        name="project_detail.html",
        context={"project": project, "versions": versions, "latest": latest, "source_files": source_files, "file_recommendations": file_recommendations, "recommended": recommended, "generated_code": generate_recommended_code(latest.get("detected_language", "Python"), recommended) if latest else ""},
    )


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)