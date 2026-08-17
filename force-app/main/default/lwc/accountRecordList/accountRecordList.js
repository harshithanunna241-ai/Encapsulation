import { LightningElement, wire } from 'lwc';
import collectOrgRecords from '@salesforce/apex/OrgRecordCollectorHandler.collectOrgRecords';

const COLUMNS = [
    {
        label: 'Account Name',
        fieldName: 'recordUrl',
        type: 'url',
        typeAttributes: { label: { fieldName: 'Name' }, target: '_blank' }
    },
    { label: 'Phone', fieldName: 'Phone', type: 'phone' },
    { label: 'Industry', fieldName: 'Industry' },
    { label: 'Type', fieldName: 'Type' },
    { label: 'Created Date', fieldName: 'CreatedDate', type: 'date' }
];

export default class AccountRecordList extends LightningElement {
    columns = COLUMNS;
    searchKey = '';
    error;
    records = [];
    selectedRecord;

    @wire(collectOrgRecords)
    wiredAccounts({ data, error }) {
        if (data) {
            this.records = data.map((row) => ({
                ...row,
                recordUrl: '/' + row.Id
            }));
            this.error = undefined;
        } else if (error) {
            this.records = [];
            this.error = this.reduceError(error);
        }
    }

    get filteredRecords() {
        const key = this.searchKey.toLowerCase();
        if (!key) {
            return this.records;
        }
        return this.records.filter((row) =>
            [row.Name, row.Phone, row.Industry, row.Type]
                .filter(Boolean)
                .some((value) => String(value).toLowerCase().includes(key))
        );
    }

    get recordCount() {
        return this.filteredRecords.length;
    }

    handleSearch(event) {
        this.searchKey = event.target.value;
    }

    handleRowSelection(event) {
        const selectedRows = event.detail.selectedRows;
        this.selectedRecord = selectedRows.length ? selectedRows[0] : undefined;
    }

    get selectedSubtitle() {
        if (!this.selectedRecord) {
            return '';
        }
        return [this.selectedRecord.Industry, this.selectedRecord.Type]
            .filter(Boolean)
            .join(' • ');
    }

    reduceError(error) {
        if (Array.isArray(error.body)) {
            return error.body.map((e) => e.message).join(', ');
        }
        if (error.body && error.body.message) {
            return error.body.message;
        }
        return error.message || 'Unable to load Account records.';
    }
}
