import cv2 as cv
import os
import pickle
from insightface.app import FaceAnalysis
from sklearn.svm import SVC

app = FaceAnalysis()
app.prepare(ctx_id=0)
embeddings = []
labels = []

for person_name in os.listdir('faces'):
    print(person_name)
    for image_name in os.listdir(f'./faces/{person_name}'):
        print(image_name)
        img = cv.imread(f'./faces/{person_name}/{image_name}')
        faces = app.get(img)
        print(f"faces detected: {len(faces)}")
        if len(faces) >= 1:
            print(f"face found in {image_name}")
            image = faces[0].embedding
            embeddings.append(image)
            print(f"embeddings count: {len(embeddings)}")
            labels.append(person_name)
        else:
            print(f"face found in {image_name}")
svm = SVC(kernel='linear', probability=True)
svm.fit(embeddings, labels)

with open('model.pkl', 'wb') as f:
    pickle.dump(svm, f)
    print('model saved')
    f.close()