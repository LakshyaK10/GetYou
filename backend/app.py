from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import pickle
from werkzeug.utils import secure_filename
from utils.face_utils import (
    extract_face_encoding,
    find_matching_faces,
    process_gallery_images,
    process_single_image
)

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Configuration
UPLOAD_FOLDER = 'uploads'
GALLERY_FOLDER = 'gallery'
ENCODINGS_FILE = 'face_encodings.pkl'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
ADMIN_PASSWORD = 'lakshya0487'  

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['GALLERY_FOLDER'] = GALLERY_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create directories if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(GALLERY_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'message': 'Server is running'})

@app.route('/api/process-gallery', methods=['POST'])
def process_gallery():
    """Process all images in gallery folder and create encodings"""
    try:
        gallery_path = app.config['GALLERY_FOLDER']
        
        # Check if gallery folder has images
        image_files = [f for f in os.listdir(gallery_path) 
                      if allowed_file(f)]
        
        if not image_files:
            return jsonify({
                'success': False,
                'message': 'No images found in gallery folder'
            }), 400
        
        # Process gallery images
        encodings_data = process_gallery_images(gallery_path)
        
        # Save encodings to file
        with open(ENCODINGS_FILE, 'wb') as f:
            pickle.dump(encodings_data, f)
        
        return jsonify({
            'success': True,
            'message': f'Successfully processed {len(encodings_data)} images',
            'images_processed': len(encodings_data)
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error processing gallery: {str(e)}'
        }), 500

@app.route('/api/upload-selfie', methods=['POST'])
def upload_selfie():
    """Upload selfie and find matching faces in gallery"""
    try:
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'message': 'No file uploaded'
            }), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({
                'success': False,
                'message': 'No file selected'
            }), 400
        
        if not allowed_file(file.filename):
            return jsonify({
                'success': False,
                'message': 'Invalid file type. Only PNG, JPG, JPEG allowed'
            }), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Extract face encoding from uploaded selfie
        selfie_encoding = extract_face_encoding(filepath)
        
        if selfie_encoding is None:
            # Clean up uploaded file
            os.remove(filepath)
            return jsonify({
                'success': False,
                'message': 'No face detected in the uploaded image'
            }), 400
        
        # Load gallery encodings
        if not os.path.exists(ENCODINGS_FILE):
            return jsonify({
                'success': False,
                'message': 'Gallery not processed. Please process gallery first.'
            }), 400
        
        with open(ENCODINGS_FILE, 'rb') as f:
            gallery_encodings = pickle.load(f)
        
        matches = find_matching_faces(
            selfie_encoding, 
            gallery_encodings,
            tolerance=0.55,  # More lenient to catch more matches
            min_similarity=50  # Lower threshold to include more results
        )
        
        # Clean up uploaded file
        os.remove(filepath)
        
        return jsonify({
            'success': True,
            'message': f'Found {len(matches)} matching images',
            'matches': matches
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error processing selfie: {str(e)}'
        }), 500

@app.route('/api/gallery/<filename>')
def serve_gallery_image(filename):
    """Serve images from gallery folder"""
    return send_from_directory(app.config['GALLERY_FOLDER'], filename)

@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    """Admin login endpoint"""
    try:
        data = request.get_json()
        password = data.get('password', '')
        
        if password == ADMIN_PASSWORD:
            return jsonify({
                'success': True,
                'message': 'Login successful'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Invalid password'
            }), 401
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@app.route('/api/admin/upload-photos', methods=['POST'])
def admin_upload_photos():
    """Admin endpoint to upload multiple photos to gallery"""
    try:
        # Check password
        password = request.form.get('password', '')
        if password != ADMIN_PASSWORD:
            return jsonify({
                'success': False,
                'message': 'Unauthorized'
            }), 401
        
        # Check if files are present
        if 'files' not in request.files:
            return jsonify({
                'success': False,
                'message': 'No files uploaded'
            }), 400
        
        files = request.files.getlist('files')
        
        if not files or files[0].filename == '':
            return jsonify({
                'success': False,
                'message': 'No files selected'
            }), 400
        
        # Load existing encodings or create new dict
        if os.path.exists(ENCODINGS_FILE):
            with open(ENCODINGS_FILE, 'rb') as f:
                encodings_data = pickle.load(f)
        else:
            encodings_data = {}
        
        uploaded_count = 0
        processed_count = 0
        skipped_files = []
        
        for file in files:
            if file and allowed_file(file.filename):
                # Save file to gallery
                filename = secure_filename(file.filename)
                
                # Handle duplicate filenames
                counter = 1
                original_filename = filename
                while os.path.exists(os.path.join(app.config['GALLERY_FOLDER'], filename)):
                    name, ext = os.path.splitext(original_filename)
                    filename = f"{name}_{counter}{ext}"
                    counter += 1
                
                filepath = os.path.join(app.config['GALLERY_FOLDER'], filename)
                file.save(filepath)
                uploaded_count += 1
                
                # Process the image immediately
                result = process_single_image(filepath, filename, encodings_data)
                if result:
                    encodings_data.update(result)
                    processed_count += len(result)
                else:
                    skipped_files.append(filename)
            else:
                skipped_files.append(file.filename)
        
        # Save updated encodings
        with open(ENCODINGS_FILE, 'wb') as f:
            pickle.dump(encodings_data, f)
        
        message = f'Uploaded {uploaded_count} files, processed {processed_count} face encodings'
        if skipped_files:
            message += f'. Skipped: {", ".join(skipped_files)}'
        
        return jsonify({
            'success': True,
            'message': message,
            'uploaded': uploaded_count,
            'processed': processed_count,
            'skipped': len(skipped_files)
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error uploading photos: {str(e)}'
        }), 500

@app.route('/api/admin/delete-photo/<filename>', methods=['DELETE'])
def admin_delete_photo(filename):
    """Admin endpoint to delete a photo from gallery"""
    try:
        # Check password
        password = request.args.get('password', '')
        if password != ADMIN_PASSWORD:
            return jsonify({
                'success': False,
                'message': 'Unauthorized'
            }), 401
        
        filepath = os.path.join(app.config['GALLERY_FOLDER'], filename)
        
        if not os.path.exists(filepath):
            return jsonify({
                'success': False,
                'message': 'File not found'
            }), 404
        
        # Delete file
        os.remove(filepath)
        
        # Update encodings - remove all entries for this filename
        if os.path.exists(ENCODINGS_FILE):
            with open(ENCODINGS_FILE, 'rb') as f:
                encodings_data = pickle.load(f)
            
            # Remove entries for this filename (handles both single and multi-face)
            keys_to_remove = [key for key in encodings_data.keys() 
                            if encodings_data[key]['filename'] == filename]
            
            for key in keys_to_remove:
                del encodings_data[key]
            
            # Save updated encodings
            with open(ENCODINGS_FILE, 'wb') as f:
                pickle.dump(encodings_data, f)
        
        return jsonify({
            'success': True,
            'message': f'Deleted {filename}'
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error deleting photo: {str(e)}'
        }), 500

@app.route('/api/admin/gallery-images', methods=['GET'])
def admin_get_gallery_images():
    """Get list of all images in gallery"""
    try:
        password = request.args.get('password', '')
        if password != ADMIN_PASSWORD:
            return jsonify({
                'success': False,
                'message': 'Unauthorized'
            }), 401
        
        gallery_path = app.config['GALLERY_FOLDER']
        image_files = [f for f in os.listdir(gallery_path) 
                      if allowed_file(f)]
        
        # face_counts = {}
        # if os.path.exists(ENCODINGS_FILE):
        #     with open(ENCODINGS_FILE, 'rb') as f:
        #         encodings_data = pickle.load(f)
            
        #     # Count faces for each image
        #     for key, data in encodings_data.items():
        #         filename = data['filename']
        #         if filename not in face_counts:
        #             face_counts[filename] = data.get('total_faces', 1)
        
        # # Build response with face counts
        # images_data = []
        # for filename in image_files:
        #     images_data.append({
        #         'filename': filename,
        #         'face_count': face_counts.get(filename, 0)
        #     })
        
        return jsonify({
            'success': True,
            'images': image_files,
            'count': len(image_files)
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500
def gallery_stats():
    """Get statistics about gallery"""
    try:
        gallery_path = app.config['GALLERY_FOLDER']
        image_files = [f for f in os.listdir(gallery_path) 
                      if allowed_file(f)]
        
        encodings_exist = os.path.exists(ENCODINGS_FILE)
        processed_count = 0
        
        if encodings_exist:
            with open(ENCODINGS_FILE, 'rb') as f:
                encodings_data = pickle.load(f)
                processed_count = len(encodings_data)
        
        return jsonify({
            'success': True,
            'total_images': len(image_files),
            'processed_images': processed_count,
            'encodings_exist': encodings_exist
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error getting gallery stats: {str(e)}'
        }), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)