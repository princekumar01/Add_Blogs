from fastapi import FastAPI, Form
from starlette.responses import RedirectResponse
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi import Request, Depends

import model
from database import engine
from sqlalchemy.orm import Session
from fastapi import HTTPException,status
from database import get_db


app = FastAPI()
model.Base.metadata.create_all(engine)


templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
def get_all(request: Request, db: Session = Depends(get_db)):
    blogs = db.query(model.Blog).all()
    return templates.TemplateResponse("index.html", {"request": request, "all_blog": blogs})

@app.post("/submit")
async def create(request: Request,db: Session = Depends(get_db)):
    form= await request.form()  # Get the form data
    title = form.get("title")
    body = form.get("body")
    new_blog = model.Blog(title=title, body=body)
    db.add(new_blog)
    db.commit()
    db.refresh(new_blog)
    return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)

@app.get("/delete/{id}")
def destroy(id:int,db: Session = Depends(get_db)):
    blog = db.query(model.Blog).filter(model.Blog.id == id)

    if not blog.first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Blog with id {id} not found")

    blog.delete(synchronize_session=False)
    db.commit()
    return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)


@app.get("/edit/{id}", response_class=HTMLResponse)
def edit(id:int,request: Request,db: Session = Depends(get_db)):
    blog = db.query(model.Blog).filter(model.Blog.id == id).first()
    return templates.TemplateResponse("edit.html", {"request": request, "blog": blog})


@app.post("/edit_blog/{id}")
async def update_blog(id: int,db: Session = Depends(get_db),title: str = Form(...),body: str = Form(...)):
    blog = db.query(model.Blog).filter(model.Blog.id == id).first()
    if blog:
        blog.title = title
        blog.body = body
        db.commit()
        db.refresh(blog)
    return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)

