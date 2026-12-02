import pandas as pd

def export_csv(path,filename,output_dir):
    excel_file_path = f'{path}/{filename}'
    sheet_name = f'{filename[:-10]}dist'
    df = pd.read_excel(excel_file_path, sheet_name=sheet_name)

    columns_to_export = ['dist (m)', 'floors']

    # Select only the specified columns
    df_selected_columns = df[columns_to_export]

    # Save the selected columns to a CSV file
    csv_file_path = f'{output_dir}/{filename[:-5]}.csv'
    df_selected_columns.to_csv(csv_file_path, index=False)
