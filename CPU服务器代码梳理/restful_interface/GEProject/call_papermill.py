import papermill as pm
pm.execute_notebook(
   input_path = '/opt/notebooks/notebooks/new_construct_hospital/papermill_测试.ipynb',
   output_path='/opt/notebooks/notebooks/new_construct_hospital/papermill_测试_output.ipynb',
   parameters = dict(file_name='papermill_call_test.csv')
)