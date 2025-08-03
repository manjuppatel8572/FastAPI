from fastapi import FastAPI, Path, HTTPException, Query
from pydantic import BaseModel, Field, computed_field
from typing import Annotated,Literal, Optional
from fastapi.responses import JSONResponse
import json

# Pydantic model
class Patient(BaseModel):
    id: Annotated[str,Field(...,description='ID of the patient', examples=['P001'])]
    name: Annotated[str,Field(...,max_length=50, description='Name of the patient must have 0 to 50 character')]
    city: Annotated[str,Field(...,description='City where the patient is living currently')]
    age: Annotated[int ,Field(...,gt=0,lt=120, description='Age of the patient must be in between 0 and 120')]
    gender: Annotated[str, Literal['male','female','other'],Field(...,description='Gender of the patient')]
    height: Annotated[float,Field(...,gt=0, description='Height of the patient in mtrs')]
    weight: Annotated[float,Field(...,gt=0, description='Weight of the patient in kgs')]

    @computed_field
    @property
    def bmi(self)->float:
        bmi= round(self.weight/(self.height**2),2)
        return bmi
    
    @computed_field
    @property
    def verdict(self)->str:
        if self.bmi < 18.5 :
            return 'Underweight'
        elif self.bmi < 25 :
            return 'Normal'
        elif self.bmi < 30 :
            return 'Overweight'
        else:
            return 'Obese'

class PatientUpdate(BaseModel):
    
    name: Annotated[Optional[str],Field(default=None)]
    city: Annotated[Optional[str],Field(default=None)]
    age: Annotated[Optional[int], Field(gt=0,default=None)]
    gender: Annotated[Optional[str], Literal['male','female','other'], Field(default=None)]
    height: Annotated[Optional[float],Field(gt=0, default=None)]
    weight: Annotated[ Optional[float],Field(gt=0, default=None)]



# variable of FASTAPI class 
app = FastAPI()

# utility functions
def load_data():
    with open('patients.json','r') as f:
        data = json.load(f)
    return data

def save_data(data):
    with open('patients.json','w') as f:
        json.dump(data,f)


# End points of an API

# home route
@app.get("/")
def hello():
    return {'message':'Patient Management System API'}

# Route that tell about an AIP
@app.get("/about")
def about():
    return {'message': 'A fully functional API to manage your patient records'}

# Route that return all existing patients record details
@app.get('/view')
def view():
    data= load_data()
    return data

# Route to fetch specific record of the patient
@app.get('/patient/{patient_id}')
def view_patient(patient_id: str= Path(..., description='ID of the patient in the DB', examples= 'P001')):
    data = load_data()

    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail='Patient not found')

# Route to view all existing record in specific order
@app.get('/sort')
def sort_patients(sort_by: str = Query(...,description='Sort on the basis of height, weight and bmi'), order: str = Query('asc', description='sort in asc or desc order')):

    valid_fields =['age','height', 'weight', 'bmi']
    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail='Invalid order select between asc and desc')
    
    data =load_data()

    sort_order = True if order=='desc' else False

    sorted_data= sorted(data.values(),key=lambda x:x.get(sort_by,0),reverse=sort_order)
    
    return sorted_data

# Route to create or add new patient's record in database
@app.post('/create')
def create_patient(patient:Patient):
    
    # load existing data
    data = load_data()

    # check if the patient already exists
    if patient.id in data:
        raise HTTPException(status_code=400, detail="patient already exists")
    
    # new patient add to the database
    data[patient.id] = patient.model_dump(exclude=['id'])

    # save into json file
    save_data(data)
    return JSONResponse(status_code=201, content={'message':'New patient record added successfully in database'})

# End point to update patient 
@app.put('/edit/{patient_id}')
def update_patient(patient_id:str ,patient_update: PatientUpdate):
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404,detail='Patient not found')
    
    existins_patient_info= data[patient_id]

    updated_patient_info= patient_update.model_dump(exclude_unset=True)

    for key,value in updated_patient_info.items():
        existins_patient_info[key]=value

    # existing_patient_info -> pydantic object -> updated # bmi + verdict
    existins_patient_info['id']= patient_id
    patient_pydantic_obj= Patient(**existins_patient_info)

    #pydantic object ->dict
    existins_patient_info= patient_pydantic_obj.model_dump(exclude=['id'])
    
    # add this dict to database
    data[patient_id]= existins_patient_info

    # save data
    save_data(data)
    return JSONResponse(status_code=200, content={'message':'patient record updated successfully'})


@app.delete('/delete/{patient_id}')
def Delete_patient(patient_id: str):

    data= load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail='Patient not exist')
    del data[patient_id]

    save_data(data)

    return JSONResponse(status_code=200, content={'message':'Patient record Deleted successfully'})