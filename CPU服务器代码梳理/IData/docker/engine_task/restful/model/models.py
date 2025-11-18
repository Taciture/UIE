# coding: utf-8
from flask_sqlalchemy import SQLAlchemy
import pandas as pd

db = SQLAlchemy()

class BaseModel(db.Model):
    __abstract__ = True
    
    def model_to_dict(self):
        return {column.name: getattr(self, column.name) for column in self.__table__.columns}
    
    def get_dataframe(self):
        return pd.DataFrame([{column.name: None for column in self.__table__.columns}], index=[0]) 
    
    def get_dict(self):
        return {column.name: None for column in self.__table__.columns}



class ProviderDoctorActionInfo(BaseModel):
    __tablename__ = 'provider_doctor_action_info'

    id = db.Column(db.String(255, 'utf8mb4_general_ci'), primary_key=True)
    created_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    created_date = db.Column(db.DateTime)
    last_modified_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    last_modified_date = db.Column(db.DateTime)
    action_date = db.Column(db.String(255, 'utf8mb4_general_ci'))
    action_end_time = db.Column(db.DateTime)
    action_start_time = db.Column(db.DateTime)
    action_type = db.Column(db.String(255, 'utf8mb4_general_ci'))
    company_doctor_id = db.Column(db.String(255, 'utf8mb4_general_ci'))
    data_type = db.Column(db.String(255, 'utf8mb4_general_ci'))
    doctor_id = db.Column(db.String(255, 'utf8mb4_general_ci'))
    doctor_name = db.Column(db.String(255, 'utf8mb4_general_ci'))
    duration = db.Column(db.BigInteger)
    realm = db.Column(db.String(255, 'utf8mb4_general_ci'))
    source = db.Column(db.String(255, 'utf8mb4_general_ci'))
    subject = db.Column(db.String(255, 'utf8mb4_general_ci'))
    subject_id = db.Column(db.String(255, 'utf8mb4_general_ci'))



class ProviderDoctorChannel(BaseModel):
    __tablename__ = 'provider_doctor_channel'

    id = db.Column(db.BigInteger, primary_key=True)
    created_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    created_date = db.Column(db.DateTime)
    last_modified_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    last_modified_date = db.Column(db.DateTime)
    channel_value = db.Column(db.String(2550, 'utf8mb4_general_ci'))
    doctor_id = db.Column(db.String(255, 'utf8mb4_general_ci'))
    enterprise_code = db.Column(db.String(255, 'utf8mb4_general_ci'))
    is_default = db.Column(db.BIGINT())
    staff_id = db.Column(db.String(255, 'utf8mb4_general_ci'))
    doctor_channel_config_id = db.Column(db.ForeignKey('provider_doctor_channel_config.id', ondelete='RESTRICT', onupdate='RESTRICT'), index=True)

    doctor_channel_config = db.relationship('ProviderDoctorChannelConfig', primaryjoin='ProviderDoctorChannel.doctor_channel_config_id == ProviderDoctorChannelConfig.id', backref='provider_doctor_channels')



class ProviderDoctorChannelConfig(BaseModel):
    __tablename__ = 'provider_doctor_channel_config'

    id = db.Column(db.BigInteger, primary_key=True)
    created_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    created_date = db.Column(db.DateTime)
    last_modified_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    last_modified_date = db.Column(db.DateTime)
    channel_code = db.Column(db.String(255, 'utf8mb4_general_ci'))
    channel_name = db.Column(db.String(255, 'utf8mb4_general_ci'))
    enterprise_code = db.Column(db.String(255, 'utf8mb4_general_ci'))



class ProviderDoctorCustomerTag(BaseModel):
    __tablename__ = 'provider_doctor_customer_tag'

    id = db.Column(db.BigInteger, primary_key=True)
    created_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    created_date = db.Column(db.DateTime)
    last_modified_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    last_modified_date = db.Column(db.DateTime)
    added_value = db.Column(db.String(255, 'utf8mb4_general_ci'))
    enterprise_code = db.Column(db.String(255, 'utf8mb4_general_ci'), index=True)
    mobile_tag_type = db.Column(db.String(255, 'utf8mb4_general_ci'))
    owner_id = db.Column(db.String(255, 'utf8mb4_general_ci'), index=True)
    tag_type = db.Column(db.String(255, 'utf8mb4_general_ci'))
    user_id = db.Column(db.String(255, 'utf8mb4_general_ci'), index=True)
    tag_personal_id = db.Column(db.String(255, 'utf8mb4_general_ci'), index=True)
    tag_term_id = db.Column(db.String(255, 'utf8mb4_general_ci'), index=True)



class ProviderDoctorInfo(BaseModel):
    __tablename__ = 'provider_doctor_info'
    __table_args__ = (
        db.Index('UK6w2g9i4p1v6j9weorspeq1g8', 'doctor_name', 'hospital', 'department'),
    )

    id = db.Column(db.String(255, 'utf8mb4_general_ci'), primary_key=True)
    created_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    created_date = db.Column(db.DateTime)
    last_modified_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    last_modified_date = db.Column(db.DateTime)
    academic_achievement = db.Column(db.Text(collation='utf8mb4_general_ci'))
    academic_direction = db.Column(db.String(255, 'utf8mb4_general_ci'))
    academic_focus = db.Column(db.Text(collation='utf8mb4_general_ci'))
    academic_journal = db.Column(db.String(255, 'utf8mb4_general_ci'))
    administrative_position = db.Column(db.String(255, 'utf8mb4_general_ci'), index=True)
    age_range = db.Column(db.String(255, 'utf8mb4_general_ci'))
    annex_url = db.Column(db.Text(collation='utf8mb4_general_ci'))
    association_nums = db.Column(db.BigInteger)
    belong_association = db.Column(db.Text(collation='utf8mb4_general_ci'))
    certificate_no = db.Column(db.String(255, 'utf8mb4_general_ci'))
    city = db.Column(db.String(255, 'utf8mb4_general_ci'), index=True)
    city_code = db.Column(db.String(255, 'utf8mb4_general_ci'))
    company_administrative_position_code = db.Column(db.String(255, 'utf8mb4_general_ci'), index=True)
    company_department = db.Column(db.String(255, 'utf8mb4_general_ci'))
    company_doctorid = db.Column(db.String(255, 'utf8mb4_general_ci'), index=True)
    company_doctor_title_code = db.Column(db.String(255, 'utf8mb4_general_ci'), index=True)
    company_hospital = db.Column(db.String(255, 'utf8mb4_general_ci'), index=True)
    company_hospital_level_code = db.Column(db.String(255, 'utf8mb4_general_ci'))
    company_hospitalid = db.Column(db.String(255, 'utf8mb4_general_ci'), index=True)
    company_id = db.Column(db.String(255, 'utf8mb4_general_ci'))
    comprehensive_value = db.Column(db.Double(asdecimal=True))
    county = db.Column(db.String(255, 'utf8mb4_general_ci'), index=True)
    county_code = db.Column(db.String(255, 'utf8mb4_general_ci'))
    cover_illness_sales = db.Column(db.Text(collation='utf8mb4_general_ci'))
    cover_illness_sales_direct = db.Column(db.Text(collation='utf8mb4_general_ci'))
    degree_title = db.Column(db.String(255, 'utf8mb4_general_ci'))
    department = db.Column(db.String(255, 'utf8mb4_general_ci'), index=True)
    department_code = db.Column(db.String(255, 'utf8mb4_general_ci'))
    departments_rank = db.Column(db.String(255, 'utf8mb4_general_ci'))
    doctor_check_status = db.Column(db.String(255, 'utf8mb4_general_ci'))
    doctor_id = db.Column(db.String(255, 'utf8mb4_general_ci'), unique=True)
    doctor_name = db.Column(db.String(255, 'utf8mb4_general_ci'))
    doctor_outpatient_volume = db.Column(db.BigInteger)
    doctor_sex = db.Column(db.String(255, 'utf8mb4_general_ci'))
    doctor_source = db.Column(db.String(255, 'utf8mb4_general_ci'))
    doctor_title = db.Column(db.String(255, 'utf8mb4_general_ci'), index=True)
    doctor_type = db.Column(db.String(255, 'utf8mb4_general_ci'))
    doctor_validation = db.Column(db.String(255, 'utf8mb4_general_ci'))
    education_info = db.Column(db.String(255, 'utf8mb4_general_ci'))
    h_index = db.Column(db.BigInteger)
    hospital = db.Column(db.String(255, 'utf8mb4_general_ci'), index=True)
    hospital_code = db.Column(db.String(255, 'utf8mb4_general_ci'))
    hospital_id = db.Column(db.String(255, 'utf8mb4_general_ci'))
    hospital_level = db.Column(db.String(255, 'utf8mb4_general_ci'), index=True)
    hospital_type = db.Column(db.String(255, 'utf8mb4_general_ci'))
    indication = db.Column(db.String(255, 'utf8mb4_general_ci'))
    indication_network_value = db.Column(db.String(255, 'utf8mb4_general_ci'))
    inner_outer = db.Column(db.String(255, 'utf8mb4_general_ci'))
    janssenpro_info = db.Column(db.String(255, 'utf8mb4_general_ci'))
    main_academic_title = db.Column(db.Text(collation='utf8mb4_general_ci'))
    medical_treatment_impact = db.Column(db.Double(asdecimal=True))
    native_place = db.Column(db.String(255, 'utf8mb4_general_ci'))
    network_heat = db.Column(db.Double(asdecimal=True))
    outpatient_time = db.Column(db.Double(asdecimal=True))
    outpatient_type = db.Column(db.String(255, 'utf8mb4_general_ci'))
    personal_resume = db.Column(db.Text(collation='utf8mb4_general_ci'))
    practice_channel = db.Column(db.String(255, 'utf8mb4_general_ci'))
    professional_direction = db.Column(db.Text(collation='utf8mb4_general_ci'))
    province = db.Column(db.String(255, 'utf8mb4_general_ci'), index=True)
    province_code = db.Column(db.String(255, 'utf8mb4_general_ci'))
    relationship_ability = db.Column(db.Double(asdecimal=True))
    security = db.Column(db.String(255, 'utf8mb4_general_ci'))
    serving_hospital = db.Column(db.String(255, 'utf8mb4_general_ci'))
    special_achievement = db.Column(db.String(255, 'utf8mb4_general_ci'))
    status = db.Column(db.String(255, 'utf8mb4_general_ci'))
    suminflu_analyse_academic = db.Column(db.Double(asdecimal=True))
    suminflu_analyse_evaluate = db.Column(db.Double(asdecimal=True))
    suminflu_analyse_hospital = db.Column(db.Double(asdecimal=True))
    suminflu_analyse_position = db.Column(db.Double(asdecimal=True))
    suminflu_analyse_title = db.Column(db.Double(asdecimal=True))
    title_level = db.Column(db.String(255, 'utf8mb4_general_ci'))
    update_time = db.Column(db.DateTime)
    verification_status = db.Column(db.String(255, 'utf8mb4_general_ci'))
    work_info = db.Column(db.String(255, 'utf8mb4_general_ci'))
    working_time = db.Column(db.String(255, 'utf8mb4_general_ci'))



class ProviderDoctorTagGroup(BaseModel):
    __tablename__ = 'provider_doctor_tag_group'

    id = db.Column(db.String(255, 'utf8mb4_general_ci'), primary_key=True)
    created_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    created_date = db.Column(db.DateTime)
    last_modified_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    last_modified_date = db.Column(db.DateTime)
    customer_number = db.Column(db.Integer)
    enterprise_code = db.Column(db.String(255, 'utf8mb4_general_ci'), index=True)
    group_explain = db.Column(db.String(255, 'utf8mb4_general_ci'))
    group_name = db.Column(db.String(255, 'utf8mb4_general_ci'))
    group_type = db.Column(db.String(255, 'utf8mb4_general_ci'))
    is_custom = db.Column(db.BIGINT())
    is_enable = db.Column(db.BIGINT())
    is_fall_back = db.Column(db.BIGINT())
    is_relation = db.Column(db.BIGINT())
    position = db.Column(db.Integer, index=True)
    tag_folder_id = db.Column(db.String(255, 'utf8mb4_general_ci'), index=True)



class ProviderDoctorTagTerm(BaseModel):
    __tablename__ = 'provider_doctor_tag_term'

    id = db.Column(db.String(255, 'utf8mb4_general_ci'), primary_key=True)
    created_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    created_date = db.Column(db.DateTime)
    last_modified_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    last_modified_date = db.Column(db.DateTime)
    customer_number = db.Column(db.Integer)
    enterprise_code = db.Column(db.String(255, 'utf8mb4_general_ci'), index=True)
    position = db.Column(db.Integer, index=True)
    tag_number_type = db.Column(db.String(255, 'utf8mb4_general_ci'))
    tag_term_type = db.Column(db.String(255, 'utf8mb4_general_ci'))
    term_explain = db.Column(db.String(255, 'utf8mb4_general_ci'))
    term_value = db.Column(db.String(255, 'utf8mb4_general_ci'))
    tag_group_id = db.Column(db.String(255, 'utf8mb4_general_ci'), index=True)



class ProviderDoctorVisit(BaseModel):
    __tablename__ = 'provider_doctor_visit'

    id = db.Column(db.String(255, 'utf8mb4_general_ci'), primary_key=True)
    created_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    created_date = db.Column(db.DateTime)
    last_modified_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    last_modified_date = db.Column(db.DateTime)
    enterprise_code = db.Column(db.String(255, 'utf8mb4_general_ci'))
    memo_generation_type = db.Column(db.String(255, 'utf8mb4_general_ci'))
    memorandum = db.Column(db.String(255, 'utf8mb4_general_ci'))
    owner_id = db.Column(db.String(255, 'utf8mb4_general_ci'))
    owner_type = db.Column(db.String(255, 'utf8mb4_general_ci'))
    product_id = db.Column(db.String(255, 'utf8mb4_general_ci'))
    record_status = db.Column(db.BIGINT())
    visit_duration = db.Column(db.String(255, 'utf8mb4_general_ci'))
    visit_purpose = db.Column(db.String(255, 'utf8mb4_general_ci'))
    visit_result = db.Column(db.String(255, 'utf8mb4_general_ci'))
    visit_time = db.Column(db.DateTime)
    visit_type = db.Column(db.String(255, 'utf8mb4_general_ci'))



class ProviderSystemUserInfo(BaseModel):
    __tablename__ = 'provider_system_user_info'

    username = db.Column(db.String(255, 'utf8mb4_general_ci'), primary_key=True)
    created_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    created_date = db.Column(db.DateTime)
    last_modified_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    last_modified_date = db.Column(db.DateTime)
    avatar = db.Column(db.String(255, 'utf8mb4_general_ci'))
    email = db.Column(db.String(255, 'utf8mb4_general_ci'))
    enName = db.Column(db.String(255, 'utf8mb4_general_ci'))
    enabled = db.Column(db.BIGINT())
    name = db.Column(db.String(255, 'utf8mb4_general_ci'))
    phone = db.Column(db.String(255, 'utf8mb4_general_ci'))
    phoneStatus = db.Column(db.BIGINT())
    telephone = db.Column(db.String(255, 'utf8mb4_general_ci'))
    en_name = db.Column(db.String(255, 'utf8mb4_general_ci'))
    phone_status = db.Column(db.BIGINT())
    attributes = db.Column(db.String(255, 'utf8mb4_general_ci'))
    first_name = db.Column(db.String(255, 'utf8mb4_general_ci'))
    id = db.Column(db.String(255, 'utf8mb4_general_ci'))
    last_name = db.Column(db.String(255, 'utf8mb4_general_ci'))
    enterprise_id = db.Column(db.String(255, 'utf8mb4_general_ci'), index=True)



class ProviderTaskInfo(BaseModel):
    __tablename__ = 'provider_task_info'

    id = db.Column(db.BigInteger, primary_key=True)
    created_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    created_date = db.Column(db.DateTime)
    last_modified_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    last_modified_date = db.Column(db.DateTime)
    create_user_id = db.Column(db.String(255, 'utf8mb4_general_ci'))
    currency_id = db.Column(db.String(255, 'utf8mb4_general_ci'))
    customer_num = db.Column(db.Integer)
    end_time = db.Column(db.DateTime)
    is_important = db.Column(db.BIGINT())
    recipient_id = db.Column(db.String(255, 'utf8mb4_general_ci'))
    remark = db.Column(db.String(200, 'utf8mb4_general_ci'))
    shared_num = db.Column(db.Integer)
    start_time = db.Column(db.DateTime)
    task_description = db.Column(db.String(500, 'utf8mb4_general_ci'))
    task_info_cover_type = db.Column(db.String(255, 'utf8mb4_general_ci'))
    task_info_source_type = db.Column(db.String(255, 'utf8mb4_general_ci'))
    task_info_status_type = db.Column(db.String(255, 'utf8mb4_general_ci'))
    task_info_type = db.Column(db.String(255, 'utf8mb4_general_ci'))
    visit_record_id = db.Column(db.String(255, 'utf8mb4_general_ci'))
    system_recommend = db.Column(db.BIGINT())
    task_remind_time_type = db.Column(db.String(255, 'utf8mb4_general_ci'))
    times = db.Column(db.Integer)



class ProviderEngineTaskInfo(BaseModel):
    __tablename__ = 'provider_engine_task_info'

    id = db.Column(db.BigInteger, primary_key=True)
    created_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    created_date = db.Column(db.DateTime)
    last_modified_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    last_modified_date = db.Column(db.DateTime)
    create_user_id = db.Column(db.String(255, 'utf8mb4_general_ci'))
    currency_id = db.Column(db.String(255, 'utf8mb4_general_ci'))
    customer_num = db.Column(db.Integer)
    end_time = db.Column(db.DateTime)
    is_important = db.Column(db.BIGINT())
    recipient_id = db.Column(db.String(255, 'utf8mb4_general_ci'))
    remark = db.Column(db.String(200, 'utf8mb4_general_ci'))
    shared_num = db.Column(db.Integer)
    start_time = db.Column(db.DateTime)
    task_description = db.Column(db.String(500, 'utf8mb4_general_ci'))
    task_info_cover_type = db.Column(db.String(255, 'utf8mb4_general_ci'))
    task_info_source_type = db.Column(db.String(255, 'utf8mb4_general_ci'))
    task_info_status_type = db.Column(db.String(255, 'utf8mb4_general_ci'))
    task_info_type = db.Column(db.String(255, 'utf8mb4_general_ci'))
    visit_record_id = db.Column(db.String(255, 'utf8mb4_general_ci'))
    system_recommend = db.Column(db.BIGINT())
    task_remind_time_type = db.Column(db.String(255, 'utf8mb4_general_ci'))
    times = db.Column(db.Integer)
    


class ProviderEngineTaskConfig(BaseModel):
    __tablename__ = 'provider_engine_task_config'

    id = db.Column(db.BigInteger, primary_key=True)
    created_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    created_date = db.Column(db.DateTime)
    last_modified_by = db.Column(db.String(255, 'utf8mb4_general_ci'))
    last_modified_date = db.Column(db.DateTime)
    second_config_name = db.Column(db.String(255, 'utf8mb4_general_ci'))
    config_name = db.Column(db.String(255, 'utf8mb4_general_ci'))
    config_value = db.Column(db.String(255, 'utf8mb4_general_ci'))
    tag_name = db.Column(db.String(255, 'utf8mb4_general_ci'))
    task_config_type = db.Column(db.String(255, 'utf8mb4_general_ci'))