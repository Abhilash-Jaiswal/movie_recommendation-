# 📸 Project Images Directory

This folder contains screenshots and images used in the main README.md file.

## 📋 Image Locations & Descriptions

Add your project screenshots here:

### 1. **homepage.png**

- **Description**: Main search interface showing the movie search input field
- **Size**: Recommended 1200x600px
- **How to add**:
  1.  Take a screenshot of the Streamlit app homepage
  2.  Save as `homepage.png` in this folder
  3.  The README will automatically display it

### 2. **recommendations.png**

- **Description**: Movie details page with recommendations (TF-IDF and genre-based)
- **Size**: Recommended 1200x800px
- **How to add**:
  1.  Take a screenshot after searching for a movie
  2.  Include the movie details card and recommendation cards
  3.  Save as `recommendations.png`

### 3. **mobile-view.png**

- **Description**: Mobile responsive view of the application
- **Size**: Recommended 400x800px
- **How to add**:
  1.  Open the Streamlit app in mobile view or use browser dev tools
  2.  Take a screenshot showing responsive design
  3.  Save as `mobile-view.png`

### 4. **api-docs.png** (Optional)

- **Description**: FastAPI interactive API documentation
- **How to add**:
  1.  Navigate to `http://localhost:8000/docs`
  2.  Take a screenshot of the Swagger UI
  3.  Save as `api-docs.png`

### 5. **deployment.png** (Optional)

- **Description**: Render deployment dashboard
- **How to add**:
  1.  Take a screenshot of the deployed app on Render
  2.  Show the deployment status/logs
  3.  Save as `deployment.png`

---

## 🎨 Image Format Guidelines

- **Format**: PNG or JPG
- **Resolution**: 1200x600px or larger (high quality)
- **Size**: Keep under 500KB for fast loading
- **Quality**: Clear, readable text and UI elements
- **Appearance**: Dark mode or light mode (consistent with your theme)

---

## 📸 How to Take Screenshots

### On Windows

- **Entire Screen**: `Print Screen` key
- **Active Window**: `Alt + Print Screen`
- **Snip Tool**: Press `Win + Shift + S` for region selection
- **Snipping Tool App**: Built-in Windows app for precise screenshots

### Taking Screenshots of Streamlit App

1. Run `streamlit run app.py`
2. Use browser DevTools (F12) for mobile view if needed
3. Capture the main content area
4. Crop to focus on important elements

### Taking Screenshots of FastAPI Docs

1. Start FastAPI: `uvicorn main:app --reload`
2. Open browser to `http://localhost:8000/docs`
3. Screenshot the API endpoints and example requests

---

## 🗂️ File Organization

```
images/
├── README.md (this file)
├── homepage.png
├── recommendations.png
├── mobile-view.png
├── api-docs.png (optional)
└── deployment.png (optional)
```

---

## 💡 Tips for Better Screenshots

1. **Clean UI**: Close unnecessary tabs and windows
2. **Consistent Theme**: Use the same color scheme throughout
3. **Show Features**: Include interactive elements and results
4. **Include Context**: Show both input (search) and output (recommendations)
5. **High Quality**: Use highest resolution available
6. **Readable Text**: Ensure fonts are large and clear

---

## 🔄 Updating Images

When you add new features or make UI changes:

1. Take new screenshots
2. Replace old image files with new ones
3. Keep the same filenames
4. The README will automatically use the updated images

---

## 📝 Notes

- Images are referenced in the main `../readme.md` file
- All image paths in README use relative paths: `./images/filename.png`
- To add/change images, simply replace the files in this directory
- Uncomment image lines in README.md to activate them once images are ready

---

**Ready to add images? Simply save your screenshots here and update the README!**
