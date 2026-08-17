import { LightningElement, wire } from 'lwc';
import collectOrgContacts from '@salesforce/apex/OrgRecordCollectorHandler.collectOrgContacts';

const COLUMNS = [
    {
        label: 'Contact Name',
        fieldName: 'recordUrl',
        type: 'url',
        typeAttributes: { label: { fieldName: 'Name' }, target: '_blank' }
    },
    { label: 'Email', fieldName: 'Email', type: 'email' },
    { label: 'Phone', fieldName: 'Phone', type: 'phone' },
    { label: 'Account', fieldName: 'accountName' },
    { label: 'Created Date', fieldName: 'CreatedDate', type: 'date' }
];

export default class ContactRecordList extends LightningElement {
    columns = COLUMNS;
    searchKey = '';
    error;
    records = [];
    selectedRecord;

    @wire(collectOrgContacts)
    wiredContacts({ data, error }) {
        if (data) {
            this.records = data.map((row) => ({
                ...row,
                recordUrl: '/' + row.Id,
                accountName: row.Account ? row.Account.Name : ''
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
            [row.Name, row.Email, row.Phone, row.accountName]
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
        return this.selectedRecord ? this.selectedRecord.accountName : '';
    }

    reduceError(error) {
        if (Array.isArray(error.body)) {
            return error.body.map((e) => e.message).join(', ');
        }
        if (error.body && error.body.message) {
            return error.body.message;
        }
        return error.message || 'Unable to load Contact records.';
    }
}
