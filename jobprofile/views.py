from django.shortcuts import render,redirect
from django.conf import settings
from django.views.decorators.cache import never_cache
from bson import ObjectId

def homepage(request):
    return render(request,"index.html")

def register(request):
    return render(request,"Registration.html")

def adduser(request):
    if request.method=="POST":
        uid=request.POST.get("userid")
        psw=request.POST.get("password")
        typ=request.POST.get("usertype")
        print(f"{uid} | {psw} | {typ}")
        dic={}
        dic["userid"]=uid
        dic["password"]=psw
        dic["usertype"]=typ
        print(dic)
        try:
            coll=settings.DB["users"]
            coll.insert_one(dic)
            msg="success"
        except Exception as e:
            print(e)
            msg="failed"
    
    return render(request,"Registrationstatus.html",{"status":msg})

def login(request):
    if request.method == "POST":
        uid = request.POST.get("userid")
        ps = request.POST.get("password")

        coll = settings.DB["users"]
        user = coll.find_one({"userid": uid, "password": ps})
        print(user)

        if user:
            request.session['authenticated'] = True
            request.session['user'] = uid

            if user["usertype"] == "Seeker":
                return redirect('/seekerDashboard/')
            else:
                return redirect('/recruiterDashboard/')
        else:
            return render(request, "index.html", {
                "error": "Invalid username or password. Please try again."
            })
    return render(request, "index.html")

# =========================    seeker  dashboard =============================================
@never_cache
def seeker(request):
    userid = request.session.get('user')
    if not userid:
        return redirect('/login/')
    return render(request, "seeker_dashboard.html", {"userid": userid})


# =========================    seeker  profile page =============================================

def newprofile(request):
    return render(request,"addprofile.html")

# =========================    seeker  adding profile page =============================================

@never_cache
def addprofile(request):
    if request.method=="POST":
        nm=request.POST.get("name")
        gn=request.POST.get("gender")
        ag=int(request.POST.get("age"))
        ct=request.POST.get("city")
        mo=request.POST.get("mobile")
        em=request.POST.get("emailid")
        ql=request.POST.get("qualification")
        ex=int(request.POST.get("experience"))
        ln=request.POST.getlist("languages")
        db=request.POST.getlist("databases")
        fr=request.POST.getlist("frameworks")
        cl=request.POST.getlist("cloud")
        ai=request.POST.getlist("ai_models")
        other_skills=request.POST.get("other_skills")
        
        dic={}
        dic["userid"]=request.session.get('user')
        dic["name"]=nm
        dic["gender"]=gn
        dic["age"]=ag
        dic["city"]=ct
        dic["mobile"]=mo
        dic["emailid"]=em
        dic["qualification"]=ql
        dic["experience"]=ex
        dic["languages"]=ln
        dic["databases"]=db
        dic["frameworks"]=fr
        dic["cloud"]=cl
        dic["aimodels"]=ai
        dic["otherskills"]= other_skills
        coll=settings.DB["profile"]
        coll.insert_one(dic)
    return render(request,"profilestatus.html")

# =========================    seeker  modify profile page =============================================


@never_cache
def modifyprofile(request):
    userid = request.session.get("user")
    coll = settings.DB["profile"]
    profile = coll.find_one({"userid": userid})

    if not profile:
        return render(request, "modifystatus.html", {"status": "No profile found to modify"})
    return render(request, "modifyprofile.html", {
        "profile": profile,
        "profile_id": str(profile["_id"])
    })

# =========================    seeker  update  page =============================================

@never_cache
def updateprofile(request):
    if request.method == "POST":
        profile_id = request.POST.get("profile_id")

        mo = request.POST.get("mobile")
        em = request.POST.get("emailid")
        ex = request.POST.get("experience")
        other_skills = request.POST.get("other_skills")

        dic = {}
        dic["mobile"] = mo
        dic["emailid"] = em
        dic["experience"] = ex
        dic["other_skills"] = other_skills
        coll = settings.DB["profile"]

        try:
            result = coll.update_one(
                {"_id": ObjectId(profile_id)},
                {"$set": dic}
            )

            print("Matched:", result.matched_count, "Modified:", result.modified_count)

            if result.matched_count > 0:
                msg = "Profile updated successfully!"
            else:
                msg = "Profile not found in database."
        except:
            msg = "Error while updating profile."

        return render(request, "modifystatus.html", {"status": msg})

    return redirect("/modifyprofile/")

# =========================    seeker  delete profile page =============================================

def deleteprofile(request):
    userid = request.session.get("user")
    coll = settings.DB["profile"]
    profile = coll.find_one({"userid": userid})  

    if not profile:
        return render(request, "deletestatus.html", {"status": "No profile found to delete"})

    return render(request, "deleteprofile.html", {"profile": profile})


def removeprofile(request):
    if request.method == "POST":
        userid = request.session.get("user")
        coll = settings.DB["profile"]

        result = coll.delete_one({"userid": userid})
        if result.deleted_count > 0:
            msg = "Profile deleted successfully ✅"
        else:
            msg = "No profile found to delete ⚠️"

        return render(request, "deletestatus.html", {"status": msg})

    return redirect("/seekerDashboard/")

# ========================= seeker display profile page =============================================


@never_cache
def myprofile(request):
    userid = request.session.get("user")
    coll = settings.DB["profile"]
    profile = coll.find_one({"userid": userid})
    return render(request, "displayprofile.html", {"profile": profile})

# ========================= forgot password    =============================================

@never_cache
def forgotpassword(request):
    status = None 
    if request.method == "POST":
        user_id = request.POST.get("userId")
        new_password = request.POST.get("newPassword")
        confirm_password = request.POST.get("confirmPassword")

        if new_password != confirm_password:
            status = "❌ Passwords do not match!"
        else:
            coll = settings.DB["users"] 
            user = coll.find_one({"userid": user_id})

            if user:
                coll.update_one({"userid": user_id}, {"$set": {"password": new_password}})
                status = "✅ Password successfully updated!"
            else:
                status = "⚠️ User ID not found!"

    return render(request, "forgot-password.html", {"status": status})

# =========================  recruiter dashboard page =============================================

@never_cache
def recruiter(request):
    userid = request.session.get('user')
    if not userid:
        return redirect('/login/')
    return render(request, "recruiter_dashboard.html", {"userid": userid})

# =========================  search profile  page =============================================

def searchprofile(request):
    coll = settings.DB["profile"]

    skill = request.GET.get("skill")
    role = request.GET.get("role")
    experience = request.GET.get("experience")
    location = request.GET.get("location")
    query = {}
    if skill:
        query["$or"] = [
            {"languages": {"$regex": skill, "$options": "i"}},  # $regx => Regular Expression => Look for text that contains what user enters.
            {"frameworks": {"$regex": skill, "$options": "i"}}, # $options: "i" => means case-insensitive search. (used from Chatgpt)
            {"databases": {"$regex": skill, "$options": "i"}},
            {"cloud": {"$regex": skill, "$options": "i"}},
            {"aimodels": {"$regex": skill, "$options": "i"}},
            {"other_skills": {"$regex": skill, "$options": "i"}},
        ]
    if role:
        query["qualification"] = {"$regex": role, "$options": "i"}
    if experience:
        query["experience"] = {"$regex": experience, "$options": "i"}
    if location:
        query["city"] = {"$regex": location, "$options": "i"}
    profiles = list(coll.find(query if query else {})) 
    return render(request, "search-profile.html", {"profiles": profiles})

# =========================  Followup_page  =============================================

def followup_page(request):
    coll = settings.DB["profile"]
    seekers = list(coll.find())
    fcoll = settings.DB["followups"]
    recruiterid = request.session.get("user")

    for s in seekers:
        s["skills"] = ", ".join(
            sum([
                s.get("languages", []),
                s.get("databases", []),
                s.get("frameworks", []),
                s.get("cloud", []),
                s.get("aimodels", []),
                [s.get("otherskills", "")] if s.get("otherskills") else []
            ], [])
        )
        f = fcoll.find_one({
            "userid": s["userid"],
            "recruiterid": recruiterid
        })
        f = fcoll.find_one({
            "userid": s["userid"],
            "recruiterid": recruiterid
        })

        if f:
            s["followup_status"] = f.get("status")
            s["followup_company"] = f.get("company")
            s["followup_role"] = f.get("role")
            s["followup_location"] = f.get("location")


    return render(request, "followup.html", {"seekers": seekers})


def add_followup(request):
    if request.method == "POST":
        userid = request.POST.get("userid")
        status = request.POST.get("status")
        company = request.POST.get("company")
        role = request.POST.get("role")
        location = request.POST.get("location")

        recruiterid = request.session.get("user")

        coll = settings.DB["followups"]
        coll.update_one(
            {"userid": userid, "recruiterid": recruiterid},
            {
                "$set": {
                    "userid": userid,
                    "recruiterid": recruiterid,
                    "status": status,
                    "company": company,
                    "role": role,
                    "location": location
                }
            },                                                   # Update → changes an existing document only if it already exists
            upsert=True                                          # Upsert → Update if found, Insert if not found 
        )
        return redirect("/follow-up/")

    return redirect("/follow-up/")

# =========================  shortlisted page =============================================

def shortlisted(request):
    recruiterid = request.session.get("user")
    profile_coll = settings.DB["profile"]
    followup_coll = settings.DB["followups"]
    followups = followup_coll.find({
        "recruiterid": recruiterid,
        "status": "Shortlisted"
    })

    candidates = []
    for f in followups:
        userid = f["userid"]
        profile = profile_coll.find_one({"userid": userid})
        if profile:
            profile["company"] = f.get("company", "")
            profile["location"] = f.get("location", "")
            profile["role"] = f.get("role", "")
            profile["status"] = f.get("status", "Shortlisted")
            candidates.append(profile)
    return render(request, "shortlisted.html", {"candidates": candidates})

# =========================  Rejected page =============================================

def Rejected(request):
    recruiterid = request.session.get("user")
    profile_coll = settings.DB["profile"]
    followup_coll = settings.DB["followups"]
    followups = followup_coll.find({
        "recruiterid": recruiterid,
        "status": "Rejected"
    })

    candidates = []
    for f in followups:
        userid = f["userid"]
        profile = profile_coll.find_one({"userid": userid})
        if profile:
            profile["company"] = f.get("company", "")
            profile["location"] = f.get("location", "")
            profile["role"] = f.get("role", "")
            profile["status"] = f.get("status", "Rejected")
            candidates.append(profile)
    return render(request, "Rejected.html", {"candidates": candidates})

# =========================  Interview page =============================================

def arrange_interview(request):
    recruiterid = request.session.get("user")

    profile_coll = settings.DB["profile"]
    followup_coll = settings.DB["followups"]

    followups = followup_coll.find({
        "recruiterid": recruiterid,
        "status": {"$ne": "Rejected"}          # $ne → Not Equal
    })

    candidates = []

    for f in followups:
        userid = f["userid"]
        p = profile_coll.find_one({"userid": userid})

        if p:
            p["company"] = f.get("company", "")
            p["role"] = f.get("role", "")
            p["status"] = f.get("status", "")
            p["interview_date"] = f.get("interview_date")
            p["interview_time"] = f.get("interview_time")
            p["interview_mode"] = f.get("interview_mode")

            candidates.append(p)

    return render(request, "arrange-interview.html", {"candidates": candidates})


def save_interview(request):
    if request.method == "POST":
        userid = request.POST.get("userid")
        date = request.POST.get("date")
        time = request.POST.get("time")
        mode = request.POST.get("mode")
        company = request.POST.get("company")
        location = request.POST.get("location")
        role = request.POST.get("role")

        recruiterid = request.session.get("user")
        coll = settings.DB["interviews"]
        coll.insert_one({
            "userid": userid,
            "recruiterid": recruiterid,
            "date": date,
            "time": time,
            "mode": mode,
            "company": company,
            "location": location,
            "role": role,
            "status": "Interview Scheduled"
        })
        
        followup_coll = settings.DB["followups"]
        followup_coll.update_one(
            {"userid": userid, "recruiterid": recruiterid},
            {
             "$set": {
            "status": "Interview Scheduled",
            "interview_date": date,
            "interview_time": time,
            "interview_mode": mode,
            "company": company,
            "role": role
        }
            }
        )

        return redirect("/arrange-interview/")

    return redirect("/arrange-interview/")

# =========================  Interview report page =============================================

def interview_report(request):
    followups = settings.DB["followups"]
    all_records = list(followups.find({}))

    shortlisted = []
    contacted = []
    waiting = []
    rejected = []

    for f in all_records:
        status = f.get("status", "")
        if status == "Shortlisted":
            shortlisted.append(f)
        elif status == "Contacted":
            contacted.append(f)
        elif status == "Waiting":
            waiting.append(f)
        elif status == "Rejected":
            rejected.append(f)

    pending = contacted + waiting

    completed = shortlisted

    circle_data = [
        ("Shortlisted", len(shortlisted), "#28a745"),   # (Label, Total Count, Color)
        ("Contacted", len(contacted), "#0d6efd"),
        ("Waiting", len(waiting), "#ffc107"),
        ("Rejected", len(rejected), "#dc3545"),
    ]

    context = {
        "circle_data": circle_data,
        "pending": pending,
        "completed": completed,
        "rejected": rejected,
    }

    return render(request, "reports.html", context)







def logout(request):
    request.session.flush() 
    return redirect('/jobs/')
