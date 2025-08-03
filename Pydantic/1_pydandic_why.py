from pydantic import BaseModel, EmailStr, AnyUrl, Field, field_validator, model_validator,computed_field
from typing import List, Dict, Optional, Annotated

class Address(BaseModel):
    area: str
    city: str
    state: str
    pin: str

class Patient(BaseModel):
    name: Annotated[str,Field(max_length=25,title='Name of the patient',description='Give the name of the patient in less than 25 characters',examples=['arvind','Mukesh'])]
    email:EmailStr
    linkedin_url: AnyUrl
    age: Annotated[int,Field(gt=15, lt=120,strict=True)]
    weight: float
    height: float
    married: Annotated [bool,Field(default=False)]
    allergies: Annotated[Optional[List[str]],Field(default=None)]
    contact_detail: Dict[str,str]
    address: Address


    @field_validator('email')
    @classmethod
    def email_validtor(cls,value):
        valid_domain=['hdfc.com','icici.com']

        domain_name=value.split('@')[-1]

        if domain_name not in valid_domain:
            raise ValueError('Not a valid domain')
        return value
    

    @field_validator('name')
    @classmethod
    def transform_name(cls,value):            
        return value.upper()
    

    @field_validator('age',mode='after')
    @classmethod
    def validate_age(cls,value):
        if 0 < value < 120:
            return value
        else:
            raise ValueError('Age should be in between 0 and 120')


    @model_validator(mode='after')
    def validate_emmergency_contact_detail(cls,model):
        if model.age > 60 and 'emmergency' not in model.contact_detail:
            raise ValueError('Patients older than 60 must have an emmergency contact')
        return model
        

@computed_field
@property
def bmi(self) -> float:
    bmi = round(self.weight/(self.height**2),2)
    return bmi

def insert_patient_data(patient: Patient):

    print(patient.name)
    print(patient.email)
    print(patient.linkedin_url)
    print(patient.age)
    print(patient.weight)
    print(patient.married)
    print(patient.allergies)
    print(patient.contact_detail)
    print(patient.address)
    print(patient.bmi)
    print("data inserted into database")


address_info= {'area':'bhayandar_pada', 'city': 'Thane','state': 'Maharastra', 'pin': '400121'}
address1 = Address(**address_info)

patient_info = {'name': 'manju', 'email':'manju01@hdfc.com','linkedin_url':'http://linkedin.com/010','age':22, 'weight': 45.00, 'height': 7.15 ,'contact_detail':{'phone':'1234567890','emmergency':'1122334455'},'address':address1}

patient1 = Patient(**patient_info)

insert_patient_data(patient1)

