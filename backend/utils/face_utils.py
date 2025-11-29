# import face_recognition
# import os
# import numpy as np
# from PIL import Image

# def extract_face_encoding(image_path, tolerance=0.6):
#     """
#     Extract face encoding from an image with better accuracy
    
#     Args:
#         image_path: Path to the image file
#         tolerance: Tolerance for face detection (default: 0.6)
    
#     Returns:
#         Face encoding array or None if no face detected
#     """
#     try:
#         # Load image
#         image = face_recognition.load_image_file(image_path)
        
#         # Use HOG model (faster and no GPU memory issues)
#         face_locations = face_recognition.face_locations(image, model="hog")
#         face_encodings = face_recognition.face_encodings(image, face_locations, num_jitters=2)
        
#         if len(face_encodings) == 0:
#             print(f"No face detected in {image_path}")
#             return None
        
#         if len(face_encodings) > 1:
#             print(f"Multiple faces detected in {image_path}, using the largest face")
#             # Calculate face sizes and get the largest one
#             face_sizes = [(bottom - top) * (right - left) for top, right, bottom, left in face_locations]
#             largest_face_index = face_sizes.index(max(face_sizes))
#             return face_encodings[largest_face_index]
        
#         # Return the first face encoding
#         return face_encodings[0]
    
#     except Exception as e:
#         print(f"Error extracting face encoding from {image_path}: {str(e)}")
#         return None

# def process_gallery_images(gallery_path):
#     """
#     Process all images in gallery and create face encodings.
#     Handles multiple faces per image by storing all faces separately.
    
#     Args:
#         gallery_path: Path to gallery folder
    
#     Returns:
#         Dictionary with unique keys and face encodings for all detected faces
#     """
#     encodings_data = {}
    
#     # Supported image formats
#     valid_extensions = {'.png', '.jpg', '.jpeg', '.gif', '.bmp'}
    
#     # Get all image files from gallery
#     image_files = [f for f in os.listdir(gallery_path) 
#                    if os.path.splitext(f)[1].lower() in valid_extensions]
    
#     print(f"Processing {len(image_files)} images from gallery...")
    
#     for idx, filename in enumerate(image_files):
#         image_path = os.path.join(gallery_path, filename)
        
#         print(f"Processing {idx + 1}/{len(image_files)}: {filename}")
        
#         try:
#             # Load image
#             image = face_recognition.load_image_file(image_path)
            
#             # Use HOG model (faster, no GPU memory issues)
#             face_locations = face_recognition.face_locations(image, model="hog")
#             face_encodings = face_recognition.face_encodings(image, face_locations, num_jitters=2)
            
#             if len(face_encodings) == 0:
#                 print(f"✗ Skipped {filename} - No face detected")
#                 continue
            
#             # Store all faces found in the image
#             if len(face_encodings) == 1:
#                 # Single face - store with filename
#                 encodings_data[filename] = {
#                     'encoding': face_encodings[0],
#                     'filename': filename,
#                     'path': image_path,
#                     'face_number': 1,
#                     'total_faces': 1
#                 }
#                 print(f"✓ Successfully processed {filename} (1 face)")
#             else:
#                 # Multiple faces - store each with a unique key
#                 for face_idx, encoding in enumerate(face_encodings):
#                     unique_key = f"{filename}_face{face_idx + 1}"
#                     encodings_data[unique_key] = {
#                         'encoding': encoding,
#                         'filename': filename,
#                         'path': image_path,
#                         'face_number': face_idx + 1,
#                         'total_faces': len(face_encodings)
#                     }
#                 print(f"✓ Successfully processed {filename} ({len(face_encodings)} faces)")
                
#         except Exception as e:
#             print(f"✗ Error processing {filename}: {str(e)}")
    
#     print(f"\nCompleted! Successfully processed {len(encodings_data)} face encodings from {len(image_files)} images.")
#     return encodings_data

# def find_matching_faces(target_encoding, gallery_encodings, tolerance=0.55, min_similarity=55):
#     """
#     Find all faces in gallery that match the target face.
#     Handles multiple faces per image and groups results by image filename.
    
#     Args:
#         target_encoding: Face encoding to match against
#         gallery_encodings: Dictionary of gallery face encodings
#         tolerance: How strict the matching should be (lower = stricter, default: 0.55 - lenient for better recall)
#         min_similarity: Minimum similarity percentage to include in results (default: 55%)
    
#     Returns:
#         List of matching image filenames with similarity scores (grouped by actual filename)
#     """
#     matches_dict = {}
    
#     for key, data in gallery_encodings.items():
#         gallery_encoding = data['encoding']
#         actual_filename = data['filename']
        
#         # Calculate face distance (lower = more similar)
#         face_distance = face_recognition.face_distance([gallery_encoding], target_encoding)[0]
        
#         # Calculate similarity percentage (inverse of distance)
#         similarity = (1 - face_distance) * 100
        
#         # Apply both tolerance and minimum similarity filters
#         is_match = face_distance <= tolerance and similarity >= min_similarity
        
#         if is_match:
#             # Group by actual filename (handle multiple faces in same image)
#             if actual_filename not in matches_dict:
#                 matches_dict[actual_filename] = {
#                     'filename': actual_filename,
#                     'similarity': similarity,
#                     'distance': face_distance,
#                     'face_count': data.get('total_faces', 1)
#                 }
#             else:
#                 # If multiple faces in same image match, keep the highest similarity
#                 if similarity > matches_dict[actual_filename]['similarity']:
#                     matches_dict[actual_filename]['similarity'] = similarity
#                     matches_dict[actual_filename]['distance'] = face_distance
    
#     # Convert to list and round values
#     matches = [
#         {
#             'filename': v['filename'],
#             'similarity': round(v['similarity'], 2),
#             'distance': round(v['distance'], 4),
#             'face_count': v['face_count']
#         }
#         for v in matches_dict.values()
#     ]
    
#     # Sort by similarity (highest first)
#     matches.sort(key=lambda x: x['similarity'], reverse=True)
    
#     return matches

# def compare_faces_batch(target_encoding, gallery_encodings, tolerance=0.6):
#     """
#     Optimized batch comparison of faces
    
#     Args:
#         target_encoding: Face encoding to match against
#         gallery_encodings: Dictionary of gallery face encodings
#         tolerance: Matching tolerance
    
#     Returns:
#         List of matching filenames
#     """
#     if not gallery_encodings:
#         return []
    
#     # Extract all encodings as array
#     filenames = list(gallery_encodings.keys())
#     encodings = [gallery_encodings[f]['encoding'] for f in filenames]
    
#     # Batch compare
#     results = face_recognition.compare_faces(encodings, target_encoding, tolerance=tolerance)
    
#     # Get matches
#     matches = [filenames[i] for i, match in enumerate(results) if match]
    
#     return matches

# def get_face_locations(image_path):
#     """
#     Get locations of all faces in an image
    
#     Args:
#         image_path: Path to image
    
#     Returns:
#         List of face location tuples (top, right, bottom, left)
#     """
#     try:
#         image = face_recognition.load_image_file(image_path)
#         face_locations = face_recognition.face_locations(image)
#         return face_locations
#     except Exception as e:
#         print(f"Error getting face locations: {str(e)}")
#         return []

# def get_number_of_faces(image_path):
#     """
#     Count number of faces in an image
    
#     Args:
#         image_path: Path to image
    
#     Returns:
#         Number of faces detected
#     """
#     face_locations = get_face_locations(image_path)
#     return len(face_locations)


import face_recognition
import os
import numpy as np
from PIL import Image

def extract_face_encoding(image_path, tolerance=0.6):
    """
    Extract face encoding from an image with better accuracy
    
    Args:
        image_path: Path to the image file
        tolerance: Tolerance for face detection (default: 0.6)
    
    Returns:
        Face encoding array or None if no face detected
    """
    try:
        # Load image
        image = face_recognition.load_image_file(image_path)
        
        # Use HOG model (faster and no GPU memory issues)
        face_locations = face_recognition.face_locations(image, model="hog")
        face_encodings = face_recognition.face_encodings(image, face_locations, num_jitters=2)
        
        if len(face_encodings) == 0:
            print(f"No face detected in {image_path}")
            return None
        
        if len(face_encodings) > 1:
            print(f"Multiple faces detected in {image_path}, using the largest face")
            # Calculate face sizes and get the largest one
            face_sizes = [(bottom - top) * (right - left) for top, right, bottom, left in face_locations]
            largest_face_index = face_sizes.index(max(face_sizes))
            return face_encodings[largest_face_index]
        
        # Return the first face encoding
        return face_encodings[0]
    
    except Exception as e:
        print(f"Error extracting face encoding from {image_path}: {str(e)}")
        return None

def process_gallery_images(gallery_path):
    """
    Process all images in gallery and create face encodings.
    Handles multiple faces per image by storing all faces separately.
    
    Args:
        gallery_path: Path to gallery folder
    
    Returns:
        Dictionary with unique keys and face encodings for all detected faces
    """
    encodings_data = {}
    
    # Supported image formats
    valid_extensions = {'.png', '.jpg', '.jpeg', '.gif', '.bmp'}
    
    # Get all image files from gallery
    image_files = [f for f in os.listdir(gallery_path) 
                   if os.path.splitext(f)[1].lower() in valid_extensions]
    
    print(f"Processing {len(image_files)} images from gallery...")
    
    for idx, filename in enumerate(image_files):
        image_path = os.path.join(gallery_path, filename)
        
        print(f"Processing {idx + 1}/{len(image_files)}: {filename}")
        
        try:
            # Load image
            image = face_recognition.load_image_file(image_path)
            
            # Use HOG model (faster, no GPU memory issues)
            face_locations = face_recognition.face_locations(image, model="hog")
            face_encodings = face_recognition.face_encodings(image, face_locations, num_jitters=2)
            
            if len(face_encodings) == 0:
                print(f"✗ Skipped {filename} - No face detected")
                continue
            
            # Store all faces found in the image
            if len(face_encodings) == 1:
                # Single face - store with filename
                encodings_data[filename] = {
                    'encoding': face_encodings[0],
                    'filename': filename,
                    'path': image_path,
                    'face_number': 1,
                    'total_faces': 1
                }
                print(f"✓ Successfully processed {filename} (1 face)")
            else:
                # Multiple faces - store each with a unique key
                for face_idx, encoding in enumerate(face_encodings):
                    unique_key = f"{filename}_face{face_idx + 1}"
                    encodings_data[unique_key] = {
                        'encoding': encoding,
                        'filename': filename,
                        'path': image_path,
                        'face_number': face_idx + 1,
                        'total_faces': len(face_encodings)
                    }
                print(f"✓ Successfully processed {filename} ({len(face_encodings)} faces)")
                
        except Exception as e:
            print(f"✗ Error processing {filename}: {str(e)}")
    
    print(f"\nCompleted! Successfully processed {len(encodings_data)} face encodings from {len(image_files)} images.")
    return encodings_data

def find_matching_faces(target_encoding, gallery_encodings, tolerance=0.55, min_similarity=55):
    """
    Find all faces in gallery that match the target face.
    Handles multiple faces per image and groups results by image filename.
    
    Args:
        target_encoding: Face encoding to match against
        gallery_encodings: Dictionary of gallery face encodings
        tolerance: How strict the matching should be (lower = stricter, default: 0.55 - lenient for better recall)
        min_similarity: Minimum similarity percentage to include in results (default: 55%)
    
    Returns:
        List of matching image filenames with similarity scores (grouped by actual filename)
    """
    matches_dict = {}
    
    for key, data in gallery_encodings.items():
        gallery_encoding = data['encoding']
        actual_filename = data['filename']
        
        # Calculate face distance (lower = more similar)
        face_distance = face_recognition.face_distance([gallery_encoding], target_encoding)[0]
        
        # Calculate similarity percentage (inverse of distance)
        similarity = (1 - face_distance) * 100
        
        # Apply both tolerance and minimum similarity filters
        is_match = face_distance <= tolerance and similarity >= min_similarity
        
        if is_match:
            # Group by actual filename (handle multiple faces in same image)
            if actual_filename not in matches_dict:
                matches_dict[actual_filename] = {
                    'filename': actual_filename,
                    'similarity': similarity,
                    'distance': face_distance,
                    'face_count': data.get('total_faces', 1)
                }
            else:
                # If multiple faces in same image match, keep the highest similarity
                if similarity > matches_dict[actual_filename]['similarity']:
                    matches_dict[actual_filename]['similarity'] = similarity
                    matches_dict[actual_filename]['distance'] = face_distance
    
    # Convert to list and round values
    matches = [
        {
            'filename': v['filename'],
            'similarity': round(v['similarity'], 2),
            'distance': round(v['distance'], 4),
            'face_count': v['face_count']
        }
        for v in matches_dict.values()
    ]
    
    # Sort by similarity (highest first)
    matches.sort(key=lambda x: x['similarity'], reverse=True)
    
    return matches

def compare_faces_batch(target_encoding, gallery_encodings, tolerance=0.6):
    """
    Optimized batch comparison of faces
    
    Args:
        target_encoding: Face encoding to match against
        gallery_encodings: Dictionary of gallery face encodings
        tolerance: Matching tolerance
    
    Returns:
        List of matching filenames
    """
    if not gallery_encodings:
        return []
    
    # Extract all encodings as array
    filenames = list(gallery_encodings.keys())
    encodings = [gallery_encodings[f]['encoding'] for f in filenames]
    
    # Batch compare
    results = face_recognition.compare_faces(encodings, target_encoding, tolerance=tolerance)
    
    # Get matches
    matches = [filenames[i] for i, match in enumerate(results) if match]
    
    return matches

def get_face_locations(image_path):
    """
    Get locations of all faces in an image
    
    Args:
        image_path: Path to image
    
    Returns:
        List of face location tuples (top, right, bottom, left)
    """
    try:
        image = face_recognition.load_image_file(image_path)
        face_locations = face_recognition.face_locations(image)
        return face_locations
    except Exception as e:
        print(f"Error getting face locations: {str(e)}")
        return []

def get_number_of_faces(image_path):
    """
    Count number of faces in an image
    
    Args:
        image_path: Path to image
    
    Returns:
        Number of faces detected
    """
    face_locations = get_face_locations(image_path)
    return len(face_locations)

def process_single_image(image_path, filename, existing_encodings=None):
    """
    Process a single image and return face encodings
    
    Args:
        image_path: Path to the image file
        filename: Name of the file
        existing_encodings: Existing encodings dict (optional)
    
    Returns:
        Dictionary with face encodings for this image, or None if no faces found
    """
    try:
        # Load image
        image = face_recognition.load_image_file(image_path)
        
        # Use HOG model (faster, no GPU memory issues)
        face_locations = face_recognition.face_locations(image, model="hog")
        face_encodings = face_recognition.face_encodings(image, face_locations, num_jitters=2)
        
        if len(face_encodings) == 0:
            print(f"✗ No face detected in {filename}")
            return None
        
        result = {}
        
        # Store all faces found in the image
        if len(face_encodings) == 1:
            # Single face - store with filename
            result[filename] = {
                'encoding': face_encodings[0],
                'filename': filename,
                'path': image_path,
                'face_number': 1,
                'total_faces': 1
            }
            print(f"✓ Successfully processed {filename} (1 face)")
        else:
            # Multiple faces - store each with a unique key
            for face_idx, encoding in enumerate(face_encodings):
                unique_key = f"{filename}_face{face_idx + 1}"
                result[unique_key] = {
                    'encoding': encoding,
                    'filename': filename,
                    'path': image_path,
                    'face_number': face_idx + 1,
                    'total_faces': len(face_encodings)
                }
            print(f"✓ Successfully processed {filename} ({len(face_encodings)} faces)")
        
        return result
        
    except Exception as e:
        print(f"✗ Error processing {filename}: {str(e)}")
        return None